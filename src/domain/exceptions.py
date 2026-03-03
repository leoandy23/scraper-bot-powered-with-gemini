class ScraperError(Exception):
    """Raised when a post scraper fails to retrieve data from the network."""


class RepositoryError(Exception):
    """Raised when a company repository fails to retrieve or parse data."""


class AnalyzerError(Exception):
    """Raised when an AI analyzer fails to process or parse its response."""
