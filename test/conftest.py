import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "src"))  # the app modules
sys.path.insert(0, HERE)                              # sample_data, fit_writer
