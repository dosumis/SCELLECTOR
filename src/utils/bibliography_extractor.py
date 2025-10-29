"""
Bibliography extraction utilities for SCELLECTOR pipeline.
Extracts and standardizes references from DeepSearch results.
"""

import re
import json
from pathlib import Path
from typing import Dict, List, Optional
import logging

logger = logging.getLogger(__name__)


class BibliographyExtractor:
    """Extract and standardize references from DeepSearch markdown files"""

    def __init__(self, project_path: str):
        self.project_path = Path(project_path)
        self.deepsearch_dir = self.project_path / "DeepSearch_results"

    def extract_all_references(self) -> Dict[str, Dict]:
        """Extract all references from DeepSearch files and return standardized bibliography"""
        bibliography = {}

        if not self.deepsearch_dir.exists():
            logger.warning("DeepSearch directory not found")
            return bibliography

        for md_file in self.deepsearch_dir.glob("*.md"):
            file_refs = self._extract_from_file(md_file)
            bibliography.update(file_refs)

        logger.info(f"Extracted {len(bibliography)} references from DeepSearch files")
        return bibliography

    def _extract_from_file(self, file_path: Path) -> Dict[str, Dict]:
        """Extract references from a single markdown file"""
        refs = {}

        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()

            # Extract author-year citations
            author_year_refs = self._extract_author_year_citations(content)
            refs.update(author_year_refs)

            # Extract DOI/URL references
            url_refs = self._extract_url_references(content)
            refs.update(url_refs)

            logger.info(f"Extracted {len(refs)} references from {file_path.name}")

        except Exception as e:
            logger.error(f"Failed to extract references from {file_path.name}: {e}")

        return refs

    def _extract_author_year_citations(self, content: str) -> Dict[str, Dict]:
        """Extract author-year style citations like 'Allen et al., 2022'"""
        refs = {}

        # Pattern for author-year citations
        pattern = r'(\w+(?:\s+et\s+al\.)?),?\s+(\d{4})\)'
        matches = re.findall(pattern, content)

        for author, year in matches:
            miniref = f"{author.replace(' et al.', '')}_{year}"
            refs[miniref] = {
                "miniref": miniref,
                "title": f"Research by {author} ({year})",
                "authors": author,
                "year": int(year),
                "source": "DeepSearch_extraction"
            }

        return refs

    def _extract_url_references(self, content: str) -> Dict[str, Dict]:
        """Extract URL/DOI references from markdown links"""
        refs = {}

        # Pattern for markdown links [text](url)
        link_pattern = r'\[(\d+)\]\((https?://[^\)]+)\)'
        matches = re.findall(link_pattern, content)

        for ref_num, url in matches:
            miniref = f"ref_{ref_num}"

            # Extract domain for better naming
            domain = self._extract_domain_info(url)

            refs[miniref] = {
                "miniref": miniref,
                "title": f"Reference {ref_num} - {domain}",
                "authors": "Various",
                "year": 2023,  # Default year
                "url": url,
                "source": "DeepSearch_link"
            }

        return refs

    def _extract_domain_info(self, url: str) -> str:
        """Extract meaningful domain information from URL"""
        if "doi.org" in url or "science.org" in url:
            return "Science"
        elif "nature.com" in url:
            return "Nature"
        elif "pubmed.ncbi.nlm.nih.gov" in url:
            return "PubMed"
        elif "escholarship.org" in url:
            return "eScholarship"
        else:
            return "Academic Source"

    def get_references_for_topic(self, topic: str, max_refs: int = 3) -> List[Dict]:
        """Get most relevant references for a specific topic/cell type"""
        all_refs = self.extract_all_references()

        # For now, return first few references
        # Could be enhanced with topic matching
        ref_list = list(all_refs.values())[:max_refs]

        return ref_list

    def save_bibliography(self, output_path: Optional[str] = None) -> str:
        """Save extracted bibliography to JSON file"""
        if output_path is None:
            output_path = self.project_path / "Agent_Workspace" / "extracted_bibliography.json"

        bibliography = self.extract_all_references()

        with open(output_path, 'w') as f:
            json.dump(bibliography, f, indent=2)

        logger.info(f"Bibliography saved to {output_path}")
        return str(output_path)


def extract_project_references(project_path: str, max_refs: int = 3) -> List[Dict]:
    """Extract project-specific references from DeepSearch results"""
    extractor = BibliographyExtractor(project_path)

    # Get all references
    all_refs = extractor.extract_all_references()

    # Return the most recent/relevant references
    return list(all_refs.values())[:max_refs]