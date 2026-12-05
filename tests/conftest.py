"""Tests never touch the network: local mode, no keys."""

import os

os.environ.update(LAUNCHKIT_LOCAL="1", ASI1_API_KEY="", STRIPE_SECRET_KEY="", VERCEL_TOKEN="")
