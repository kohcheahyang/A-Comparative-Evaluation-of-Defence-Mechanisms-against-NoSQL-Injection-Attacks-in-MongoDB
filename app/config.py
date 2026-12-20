"""Central configuration. All credentials are LOCAL TEST values only."""
import os

MONGO_HOST = os.getenv("MONGO_HOST", "127.0.0.1")
MONGO_PORT = int(os.getenv("MONGO_PORT", "27017"))
DB_NAME = "shopdb"

ROOT_USER = os.getenv("MONGO_ROOT_USER", "root")
ROOT_PASS = os.getenv("MONGO_ROOT_PASS", "rootpass_local_only")

# Least-privilege application account (created by scripts/seed.py)
APP_RW_USER = "app_readonly_orders"
APP_RW_PASS = "app_pass_local_only"

# Four configurations compared in the study
#   none      : root connection, no validation        (vulnerable baseline)
#   rbac      : least-privilege DB user, no validation
#   validation: root connection, input validation only
#   combined  : least-privilege DB user + input validation (proposed)
CONFIGS = ("none", "rbac", "validation", "combined")
