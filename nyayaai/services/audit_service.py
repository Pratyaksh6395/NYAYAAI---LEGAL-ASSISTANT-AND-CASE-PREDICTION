import datetime
from config import Config
from models.db import get_audit_logs_collection

class AuditService:
    @staticmethod
    def log_action(actor: str, action: str, resource: str, ip_address: str = None, metadata: dict = None):
        """
        Record secure audit entry in audit_logs collection.
        Sensitive values like passwords/tokens must never be passed in metadata.
        """
        if not Config.ENABLE_AUDIT_LOGS:
            return

        try:
            logs_col = get_audit_logs_collection()
            clean_meta = {}
            if metadata:
                for k, v in metadata.items():
                    if 'pass' not in k.lower() and 'token' not in k.lower() and 'secret' not in k.lower():
                        clean_meta[k] = v

            entry = {
                "actor": actor or "ANONYMOUS",
                "action": action,
                "resource": resource,
                "ipAddress": ip_address or "127.0.0.1",
                "metadata": clean_meta,
                "timestamp": datetime.datetime.now(datetime.timezone.utc).isoformat()
            }
            logs_col.insert_one(entry)
        except Exception as e:
            # Audit failure shouldn't crash app, but log to stderr
            print(f"⚠️ Audit logging error: {e}")
