"""
Enhanced reference validation using pyeuropepmc library with PDF download capability.
Prioritizes DOI/PMID lookup, includes deduplication, and basic journal filtering.
"""

import re
import json
import os
from pathlib import Path
from typing import Dict, List, Optional, Set, Tuple
import logging
import time
from pyeuropepmc.search import SearchClient

logger = logging.getLogger(__name__)


class EnhancedReferenceValidator:
    """Enhanced reference validator using pyeuropepmc with PDF downloads and deduplication"""

    def __init__(self, project_path: str):
        self.project_path = Path(project_path)
        self.deepsearch_dir = self.project_path / "DeepSearch_results"
        self.references_dir = self.project_path / "References"
        self.references_dir.mkdir(exist_ok=True)

        # Initialize pyeuropepmc client
        self.search_client = SearchClient(rate_limit_delay=0.5)

        # Track processed references to avoid duplicates
        self.processed_refs: Set[str] = set()

        # Basic journal blacklist for very low quality journals
        self.journal_blacklist = {
            'international journal of sciences',
            'global journal of',
            'world journal of pharmaceutical research',
            'american journal of pharmtech research',
            # Add more predatory/very low quality journals as needed
        }

    def get_validated_references(self, max_refs: int = 3) -> List[Dict]:
        """Get validated references with full bibliographic data and PDF downloads"""

        # Step 1: Extract identifiers from DeepSearch
        identifiers = self._extract_publication_identifiers()
        logger.info(f"Found {len(identifiers)} publication identifiers")

        # Step 2: Query pyeuropepmc for each identifier
        validated_refs = []
        for identifier_type, identifier in identifiers:
            if len(validated_refs) >= max_refs:
                break

            # Skip if already processed (deduplication)
            ref_key = f"{identifier_type}:{identifier}"
            if ref_key in self.processed_refs:
                continue

            ref_data = self._query_pyeuropepmc(identifier_type, identifier)
            if ref_data and self._is_quality_journal(ref_data.get('journal', '')):
                validated_refs.append(ref_data)
                self.processed_refs.add(ref_key)

                # Try to download PDF if available
                self._download_pdf_if_available(ref_data)

        # Step 3: Fallback to text mining if needed
        if len(validated_refs) < max_refs:
            fallback_refs = self._fallback_to_text_mining(max_refs - len(validated_refs))
            validated_refs.extend(fallback_refs)

        logger.info(f"Retrieved {len(validated_refs)} validated references")
        return validated_refs

    def _extract_publication_identifiers(self) -> List[Tuple[str, str]]:
        """Extract DOIs and PMIDs from DeepSearch files"""
        identifiers = []

        if not self.deepsearch_dir.exists():
            logger.warning("DeepSearch directory not found")
            return identifiers

        for md_file in self.deepsearch_dir.glob("*.md"):
            try:
                with open(md_file, 'r', encoding='utf-8') as f:
                    content = f.read()

                # Extract DOIs (multiple patterns)
                doi_patterns = [
                    r'(?:doi\.org/|DOI:\s*)(10\.\d+/[^\s\)\]]+)',
                    r'https?://dx\.doi\.org/(10\.\d+/[^\s\)\]]+)',
                    r'https?://doi\.org/(10\.\d+/[^\s\)\]]+)'
                ]

                for pattern in doi_patterns:
                    dois = re.findall(pattern, content, re.IGNORECASE)
                    for doi in dois:
                        clean_doi = doi.strip('.,;)')
                        if clean_doi and len(clean_doi) > 7:  # Basic validation
                            identifiers.append(("DOI", clean_doi))

                # Extract PMIDs
                pmid_patterns = [
                    r'pubmed\.ncbi\.nlm\.nih\.gov/(\d+)',
                    r'PMID:\s*(\d+)',
                    r'/pubmed/(\d+)'
                ]

                for pattern in pmid_patterns:
                    pmids = re.findall(pattern, content, re.IGNORECASE)
                    for pmid in pmids:
                        if pmid and len(pmid) >= 7:  # Basic PMID validation
                            identifiers.append(("PMID", pmid.strip()))

                # Extract PMC IDs
                pmc_pattern = r'pmc\.ncbi\.nlm\.nih\.gov/articles/(PMC\d+)'
                pmcs = re.findall(pmc_pattern, content, re.IGNORECASE)
                for pmc_id in pmcs:
                    identifiers.append(("PMC", pmc_id.strip()))

            except Exception as e:
                logger.warning(f"Failed to extract identifiers from {md_file.name}: {e}")

        # Remove duplicates while preserving order
        seen = set()
        unique_identifiers = []
        for item in identifiers:
            if item not in seen:
                seen.add(item)
                unique_identifiers.append(item)

        logger.info(f"Extracted {len(unique_identifiers)} unique publication identifiers")
        return unique_identifiers

    def _query_pyeuropepmc(self, identifier_type: str, identifier: str) -> Optional[Dict]:
        """Query pyeuropepmc for bibliographic data"""
        try:
            # Use pyeuropepmc search based on identifier type
            if identifier_type == "DOI":
                query = f'DOI:"{identifier}"'
            elif identifier_type == "PMID":
                query = f'EXT_ID:{identifier}'
            elif identifier_type == "PMC":
                query = f'PMCID:{identifier}'
            else:
                return None

            # Search using pyeuropepmc client
            response = self.search_client.search(query=query, resultType='core', pageSize=1, format='json')

            if not response or 'resultList' not in response:
                return None

            results = response['resultList'].get('result', [])
            if not results:
                return None

            result = results[0]
            return self._format_pyeuropepmc_result(result, identifier_type, identifier)

        except Exception as e:
            logger.warning(f"pyeuropepmc query failed for {identifier_type}:{identifier} - {e}")
            return None

    def _format_pyeuropepmc_result(self, result: Dict, identifier_type: str, identifier: str) -> Dict:
        """Format pyeuropepmc result into standard reference format"""

        # Extract and format authors
        authors = self._format_authors(result.get('authorList', {}).get('author', []))

        # Generate proper miniref following academic convention (FirstAuthorLastName2023)
        first_author = authors.split(' et al.')[0] if ' et al.' in authors else authors.split(',')[0]
        first_author = first_author.strip()

        # Extract just the last name (handle various formats)
        if ' ' in first_author:
            # "Smith AB" -> "Smith"
            author_lastname = first_author.split()[0]
        else:
            # "Smith" -> "Smith"
            author_lastname = first_author

        # Clean lastname for miniref (remove non-alphanumeric, ensure UTF-8)
        import re
        author_lastname = re.sub(r'[^\w\u00C0-\u017F]', '', author_lastname)  # Allow accented characters

        year = result.get('pubYear', 'unknown')
        miniref = f"{author_lastname}{year}"

        # Clean title and ensure UTF-8 compliance
        title = result.get('title', 'Unknown Title')
        if title:
            title = title.strip().rstrip('.')
            # Ensure proper UTF-8 encoding
            if isinstance(title, str):
                title = title.encode('utf-8', errors='replace').decode('utf-8')

        return {
            "miniref": miniref,
            "title": title,
            "authors": authors,
            "year": int(year) if str(year).isdigit() else 2023,
            "journal": result.get('journalInfo', {}).get('journal', {}).get('title', ''),
            "volume": result.get('journalInfo', {}).get('volume', ''),
            "issue": result.get('journalInfo', {}).get('issue', ''),
            "pages": result.get('pageInfo', ''),
            "doi": result.get('doi', ''),
            "pmid": result.get('pmid', ''),
            "pmcid": result.get('pmcid', ''),
            "abstract": result.get('abstractText', ''),
            "source": f"pyeuropepmc_{identifier_type}",
            "query_identifier": identifier,
            "has_pdf": result.get('hasReferences', False),
            "is_open_access": result.get('isOpenAccess', False)
        }

    def _format_authors(self, author_list: List[Dict]) -> str:
        """Format author list from pyeuropepmc response with UTF-8 compliance"""
        if not author_list:
            return "Unknown Authors"

        authors = []
        for author in author_list[:3]:  # Take first 3 authors
            last_name = author.get('lastName', '')
            initials = author.get('initials', '') or author.get('firstName', '')[:1] if author.get('firstName') else ''

            # Ensure UTF-8 compliance for names
            if last_name:
                last_name = last_name.encode('utf-8', errors='replace').decode('utf-8')
                if initials:
                    initials = initials.encode('utf-8', errors='replace').decode('utf-8')
                    authors.append(f"{last_name} {initials}")
                else:
                    authors.append(last_name)

        if len(author_list) > 3:
            return f"{', '.join(authors)} et al."
        elif len(authors) > 1:
            return ', '.join(authors)
        elif authors:
            return authors[0]
        else:
            return "Unknown Authors"

    def _is_quality_journal(self, journal_name: str) -> bool:
        """Basic quality filter - exclude very low quality journals"""
        if not journal_name:
            return True  # Allow if no journal info

        journal_lower = journal_name.lower()

        # Check against blacklist
        for blacklisted in self.journal_blacklist:
            if blacklisted in journal_lower:
                logger.info(f"Filtering out low-quality journal: {journal_name}")
                return False

        return True

    def _download_pdf_if_available(self, ref_data: Dict) -> Optional[str]:
        """Download PDF if available and open access"""
        if not ref_data.get('is_open_access'):
            return None

        try:
            pmcid = ref_data.get('pmcid')
            pmid = ref_data.get('pmid')

            if pmcid:
                # Try downloading PDF using pyeuropepmc fulltext module
                from pyeuropepmc.fulltext import FullTextClient

                pdf_path = self.references_dir / f"{ref_data['miniref']}_{pmcid}.pdf"

                # Use pyeuropepmc fulltext capabilities if available
                try:
                    fulltext_client = FullTextClient()
                    fulltext_result = fulltext_client.get_fulltext(pmcid, format='pdf')
                    if fulltext_result:
                        with open(pdf_path, 'wb') as f:
                            f.write(fulltext_result)
                        logger.info(f"Downloaded PDF: {pdf_path}")
                        return str(pdf_path)
                except Exception as ft_e:
                    logger.debug(f"Fulltext download not available for {pmcid}: {ft_e}")

        except Exception as e:
            logger.warning(f"PDF download failed for {ref_data['miniref']}: {e}")

        return None

    def _fallback_to_text_mining(self, max_refs: int) -> List[Dict]:
        """Fallback to mining references from DeepSearch text"""
        logger.info("Using text mining fallback for additional references")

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
                pattern = r'(\w+(?:\s+et\s+al\.)?)[,\s]+(\d{4})\)'
                matches = re.findall(pattern, content)

                for author, year in matches[:max_refs]:
                    if len(fallback_refs) >= max_refs:
                        break

                    author_clean = author.replace(' et al.', '').replace(' ', '')
                    miniref = f"{author_clean}_{year}"

                    # Skip if already processed
                    if miniref in [ref['miniref'] for ref in fallback_refs]:
                        continue

                    fallback_refs.append({
                        "miniref": miniref,
                        "title": f"Research by {author} ({year})",
                        "authors": author,
                        "year": int(year),
                        "journal": "",
                        "doi": "",
                        "pmid": "",
                        "source": "text_mining_fallback",
                        "source_file": md_file.name
                    })

            except Exception as e:
                logger.warning(f"Text mining fallback failed for {md_file.name}: {e}")

        return fallback_refs

    def save_bibliography_cache(self, references: List[Dict]) -> str:
        """Save validated bibliography to cache file with UTF-8 encoding"""
        cache_path = self.project_path / "Agent_Workspace" / "enhanced_bibliography.json"

        cache_data = {
            "generated_timestamp": time.time(),
            "reference_count": len(references),
            "pdf_downloads": len([r for r in references if r.get('has_pdf')]),
            "references": references
        }

        with open(cache_path, 'w', encoding='utf-8') as f:
            json.dump(cache_data, f, indent=2, ensure_ascii=False)

        logger.info(f"Enhanced bibliography cache saved to {cache_path}")
        return str(cache_path)


# Convenience function for pipeline integration
def get_enhanced_validated_references(project_path: str, max_refs: int = 3) -> List[Dict]:
    """Get enhanced validated references with PDF downloads and deduplication"""
    validator = EnhancedReferenceValidator(project_path)
    return validator.get_validated_references(max_refs)


# Test functionality
if __name__ == "__main__":
    import sys
    if len(sys.argv) > 1:
        project_path = sys.argv[1]
        validator = EnhancedReferenceValidator(project_path)
        refs = validator.get_validated_references(3)

        print(f"Retrieved {len(refs)} enhanced validated references:")
        for i, ref in enumerate(refs, 1):
            print(f"{i}. {ref['authors']} ({ref['year']})")
            print(f"   Title: {ref['title']}")
            if ref['journal']:
                print(f"   Journal: {ref['journal']}")
            if ref['doi']:
                print(f"   DOI: {ref['doi']}")
            print(f"   Source: {ref['source']}")
            if ref.get('has_pdf'):
                print(f"   PDF Available: Yes")
            print()