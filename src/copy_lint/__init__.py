# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 Ipsion Labs
"""copy-lint: flag AI-sounding patterns in drafts (English and Chinese)."""
from .lint import lint, main, all_rules

__all__ = ["lint", "main", "all_rules"]
__version__ = "0.1.0"
