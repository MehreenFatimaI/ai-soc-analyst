"""Start the website with: streamlit run scripts/dashboard.py"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from socanalyst.app.website import main

main()
