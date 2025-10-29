"""
Reference validation and bibliographic data retrieval for SCELLECTOR.
Uses EuroPMC API for accurate citations, with DeepSearch fallback.
"""

import re
import json
import requests
from pathlib import Path
from typing import Dict, List, Optional, Tuple
import logging
import time

logger = logging.getLogger(__name__)


class ReferenceValidator:
    """Validate and enrich references using EuroPMC API with DeepSearch fallback"""

    def __init__(self, project_path: str):
        self.project_path = Path(project_path)
        self.deepsearch_dir = self.project_path / "DeepSearch_results"
        self.europmc_base_url = "https://www.ebi.ac.uk/europepmc/webservices/rest"
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'SCELLECTOR/1.0 (research tool)',
            'Accept': 'application/json'
        })

    def get_validated_references(self, max_refs: int = 3) -> List[Dict]:
        """Get validated references with full bibliographic data"""

        # Step 1: Extract DOIs and PMIDs from DeepSearch
        identifiers = self._extract_publication_identifiers()

        # Step 2: Query EuroPMC for each identifier
        validated_refs = []
        for identifier_type, identifier in identifiers[:max_refs * 2]:  # Get extra in case some fail
            ref_data = self._query_europmc(identifier_type, identifier)
            if ref_data:
                validated_refs.append(ref_data)
                if len(validated_refs) >= max_refs:
                    break

        # Step 3: Fallback to DeepSearch mining if needed
        if len(validated_refs) < max_refs:
            fallback_refs = self._fallback_to_deepsearch_mining(max_refs - len(validated_refs))
            validated_refs.extend(fallback_refs)

        logger.info(f"Retrieved {len(validated_refs)} validated references")
        return validated_refs

    def _extract_publication_identifiers(self) -> List[Tuple[str, str]]:
        """Extract DOIs and PMIDs from DeepSearch files"""
        identifiers = []

        if not self.deepsearch_dir.exists():
            return identifiers

        for md_file in self.deepsearch_dir.glob("*.md"):
            try:
                with open(md_file, 'r', encoding='utf-8') as f:
                    content = f.read()

                # Extract DOIs
                doi_pattern = r'(?:doi\.org/|DOI:\s*)(10\.\d+/[^\s\)]+)'
                dois = re.findall(doi_pattern, content, re.IGNORECASE)
                for doi in dois:
                    identifiers.append(("DOI", doi.strip()))

                # Extract PMIDs
                pmid_pattern = r'(?:pubmed\.ncbi\.nlm\.nih\.gov/|PMID:\s*)(\d+)'
                pmids = re.findall(pmid_pattern, content, re.IGNORECASE)
                for pmid in pmids:
                    identifiers.append(("PMID", pmid.strip()))

                # Extract PMC IDs
                pmc_pattern = r'pmc\.ncbi\.nlm\.nih\.gov/articles/(PMC\d+)'
                pmcs = re.findall(pmc_pattern, content, re.IGNORECASE)
                for pmc in pmcs:
                    identifiers.append(("PMC", pmc.strip()))

            except Exception as e:
                logger.warning(f"Failed to extract identifiers from {md_file.name}: {e}")

        logger.info(f"Extracted {len(identifiers)} publication identifiers")
        return identifiers

    def _query_europmc(self, identifier_type: str, identifier: str) -> Optional[Dict]:
        """Query EuroPMC API for bibliographic data"""
        try:
            # Construct query based on identifier type
            if identifier_type == "DOI":
                query = f'DOI:"{identifier}"'
            elif identifier_type == "PMID":
                query = f'EXT_ID:{identifier}'
            elif identifier_type == "PMC":
                query = f'PMCID:{identifier}'
            else:
                return None

            # Make API request
            url = f"{self.europmc_base_url}/search"
            params = {
                'query': query,
                'format': 'json',
                'resultType': 'core',
                'pageSize': 1
            }

            response = self.session.get(url, params=params, timeout=10)
            response.raise_for_status()

            data = response.json()

            if data.get('hitCount', 0) > 0 and 'resultList' in data:
                result = data['resultList']['result'][0]
                return self._format_europmc_result(result, identifier_type, identifier)

            # Rate limiting - be respectful to EuroPMC
            time.sleep(0.1)

        except Exception as e:
            logger.warning(f"EuroPMC query failed for {identifier_type}:{identifier} - {e}")

        return None

    def _format_europmc_result(self, result: Dict, identifier_type: str, identifier: str) -> Dict:
        """Format EuroPMC result into standard reference format"""

        # Extract authors
        authors = self._format_authors(result.get('authorList', {}).get('author', []))

        # Generate miniref
        first_author = authors.split(' et al.')[0] if ' et al.' in authors else authors.split(',')[0]
        year = result.get('pubYear', 'unknown')
        miniref = f"{first_author.replace(' ', '')}_{year}"

        return {
            "miniref": miniref,
            "title": result.get('title', 'Unknown Title').strip(),
            "authors": authors,
            "year": int(year) if str(year).isdigit() else 2023,
            "journal": result.get('journalInfo', {}).get('journal', {}).get('title', ''),
            "volume": result.get('journalInfo', {}).get('volume', ''),
            "pages": result.get('pageInfo', ''),
            "doi": result.get('doi', ''),
            "pmid": result.get('pmid', ''),
            "pmcid": result.get('pmcid', ''),
            "source": f"EuroPMC_API_{identifier_type}",
            "query_identifier": identifier
        }

    def _format_authors(self, author_list: List[Dict]) -> str:
        """Format author list from EuroPMC response"""
        if not author_list:
            return "Unknown Authors"

        authors = []
        for author in author_list[:3]:  # Take first 3 authors
            last_name = author.get('lastName', '')
            first_name = author.get('initials', '') or author.get('firstName', '')
            if last_name:
                if first_name:
                    authors.append(f"{last_name} {first_name}")
                else:
                    authors.append(last_name)

        if len(author_list) > 3:
            return f"{', '.join(authors)} et al."
        else:
            return ', '.join(authors)

    def _fallback_to_deepsearch_mining(self, max_refs: int) -> List[Dict]:
        """Fallback to mining references directly from DeepSearch content"""
        logger.info("Using DeepSearch fallback for additional references")

        fallback_refs = []

        if not self.deepsearch_dir.exists():
            return fallback_refs

        for md_file in self.deepsearch_dir.glob("*.md"):
            if len(fallback_refs) >= max_refs:
                break

            try:
                with open(md_file, 'r', encoding='utf-8') as f:
                    content = f.read()

                # Extract author-year citations
                pattern = r'(\w+(?:\s+et\s+al\.)?),?\s+(\d{4})\)'
                matches = re.findall(pattern, content)

                for author, year in matches[:max_refs]:
                    if len(fallback_refs) >= max_refs:
                        break

                    miniref = f"{author.replace(' et al.', '').replace(' ', '')}_{year}"

                    # Skip if we already have this reference
                    if any(ref['miniref'] == miniref for ref in fallback_refs):
                        continue

                    fallback_refs.append({
                        "miniref": miniref,
                        "title": f"Research by {author} ({year})",
                        "authors": author,
                        "year": int(year),
                        "journal": "",
                        "doi": "",
                        "pmid": "",
                        "source": "DeepSearch_fallback",
                        "source_file": md_file.name
                    })

            except Exception as e:
                logger.warning(f"Fallback mining failed for {md_file.name}: {e}")

        return fallback_refs

    def save_bibliography_cache(self, references: List[Dict],
                               output_path: Optional[str] = None) -> str:
        """Save validated bibliography to cache file"""
        if output_path is None:
            output_path = self.project_path / "Agent_Workspace" / "validated_bibliography.json"

        cache_data = {
            "generated_timestamp": time.time(),
            "reference_count": len(references),
            "references": references
        }

        with open(output_path, 'w') as f:
            json.dump(cache_data, f, indent=2)

        logger.info(f"Bibliography cache saved to {output_path}")
        return str(output_path)


def get_validated_references_for_project(project_path: str, max_refs: int = 3) -> List[Dict]:
    """Convenience function to get validated references for any project"""
    validator = ReferenceValidator(project_path)
    return validator.get_validated_references(max_refs)


def get_validated_references_for_astrocytes(project_path: str, max_refs: int = 3) -> List[Dict]:
    """Convenience function to get validated astrocyte references.
    DEPRECATED: Use get_validated_references_for_project instead."""
    import warnings
    warnings.warn(
        "get_validated_references_for_astrocytes is deprecated. Use get_validated_references_for_project instead.",
        DeprecationWarning,
        stacklevel=2
    )
    return get_validated_references_for_project(project_path, max_refs)


# Example usage and testing
if __name__ == "__main__":
    # Test the validator
    import sys
    if len(sys.argv) > 1:
        project_path = sys.argv[1]
        validator = ReferenceValidator(project_path)
        refs = validator.get_validated_references(3)

        print(f"Retrieved {len(refs)} validated references:")
        for i, ref in enumerate(refs, 1):
            print(f"{i}. {ref['authors']} ({ref['year']}). {ref['title']}")
            if ref['journal']:
                print(f"   Journal: {ref['journal']}")
            if ref['doi']:
                print(f"   DOI: {ref['doi']}")
            print(f"   Source: {ref['source']}")
            print()