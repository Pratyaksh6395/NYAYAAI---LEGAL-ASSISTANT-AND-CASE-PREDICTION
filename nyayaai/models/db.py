import os
import logging
from pymongo import MongoClient
from pymongo.errors import ConnectionFailure, ServerSelectionTimeoutError
from config import Config

logger = logging.getLogger('nyayaai.db')

class InMemoryCollection:
    """Resilient fallback collection for offline/test environments."""
    def __init__(self, name):
        self.name = name
        self._data = []

    def insert_one(self, doc):
        import copy
        import uuid
        doc_copy = copy.deepcopy(doc)
        if '_id' not in doc_copy:
            doc_copy['_id'] = str(uuid.uuid4())
        self._data.append(doc_copy)
        class Result:
            inserted_id = doc_copy['_id']
        return Result()

    def find_one(self, query=None, projection=None):
        import copy
        query = query or {}
        for item in reversed(self._data):
            match = True
            for k, v in query.items():
                if item.get(k) != v:
                    match = False
                    break
            if match:
                res = copy.deepcopy(item)
                if projection and '_id' in projection and not projection['_id']:
                    res.pop('_id', None)
                return res
        return None

    def find(self, query=None, projection=None):
        import copy
        query = query or {}
        matched = []
        for item in self._data:
            match = True
            for k, v in query.items():
                if item.get(k) != v:
                    match = False
                    break
            if match:
                res = copy.deepcopy(item)
                if projection and '_id' in projection and not projection['_id']:
                    res.pop('_id', None)
                matched.append(res)
        
        class Cursor:
            def __init__(self, items):
                self._items = items
            def sort(self, key_or_list, direction=None):
                # Simple sort support
                if isinstance(key_or_list, str):
                    key = key_or_list
                    rev = (direction == -1)
                elif isinstance(key_or_list, list) and len(key_or_list) > 0:
                    key, dir_val = key_or_list[0]
                    rev = (dir_val == -1)
                else:
                    return self
                try:
                    self._items.sort(key=lambda x: str(x.get(key, '')), reverse=rev)
                except Exception:
                    pass
                return self
            def limit(self, n):
                self._items = self._items[:n]
                return self
            def __iter__(self):
                return iter(self._items)
            def __len__(self):
                return len(self._items)
            def list(self):
                return list(self._items)

        return Cursor(matched)

    def find_one_and_update(self, query, update, return_document=None):
        import copy
        for item in self._data:
            match = True
            for k, v in query.items():
                if item.get(k) != v:
                    match = False
                    break
            if match:
                if '$set' in update:
                    item.update(copy.deepcopy(update['$set']))
                return copy.deepcopy(item)
        return None

    def update_one(self, query, update, upsert=False):
        import copy
        doc = self.find_one(query)
        if doc:
            for item in self._data:
                match = True
                for k, v in query.items():
                    if item.get(k) != v:
                        match = False
                        break
                if match:
                    if '$set' in update:
                        item.update(copy.deepcopy(update['$set']))
                    class UpdateResult:
                        matched_count = 1
                        modified_count = 1
                    return UpdateResult()
        elif upsert:
            new_doc = copy.deepcopy(query)
            if '$set' in update:
                new_doc.update(copy.deepcopy(update['$set']))
            self.insert_one(new_doc)
            class UpsertResult:
                matched_count = 0
                modified_count = 1
            return UpsertResult()
        class NoUpdateResult:
            matched_count = 0
            modified_count = 0
        return NoUpdateResult()

    def count_documents(self, query=None):
        return len(list(self.find(query)))

    def delete_one(self, query):
        doc = self.find_one(query)
        if doc:
            self._data = [d for d in self._data if d.get('_id') != doc.get('_id')]
            class DelResult:
                deleted_count = 1
            return DelResult()
        class NoDelResult:
            deleted_count = 0
        return NoDelResult()


class InMemoryDatabase:
    """In-memory database instance mimicking PyMongo Database."""
    def __init__(self):
        self._collections = {}

    def __getitem__(self, name):
        if name not in self._collections:
            self._collections[name] = InMemoryCollection(name)
        return self._collections[name]

    def get_collection(self, name):
        return self[name]


class DatabaseManager:
    _instance = None
    _client = None
    _db = None
    _is_fallback = False

    @classmethod
    def get_db(cls):
        if cls._db is None:
            cls.initialize()
        return cls._db

    @classmethod
    def is_fallback(cls):
        return cls._is_fallback

    @classmethod
    def initialize(cls):
        mongo_uri = Config.MONGO_URI
        try:
            # Try connecting with server selection timeout
            cls._client = MongoClient(mongo_uri, serverSelectionTimeoutMS=3000, connectTimeoutMS=3000)
            # Test connection
            cls._client.admin.command('ping')
            cls._db = cls._client[Config.DB_NAME]
            cls._is_fallback = False
            logger.info(" Connected to MongoDB Atlas successfully!")
        except Exception as e:
            logger.warning(f"[NyayaAI DB] MongoDB Connection note: ({e}). Initializing In-Memory Datastore Fallback.")
            cls._db = InMemoryDatabase()
            cls._is_fallback = True

        # Pre-seed default judicial and citizen demo accounts if empty
        cls._seed_default_accounts()

    @classmethod
    def _seed_default_accounts(cls):
        from services.hash_service import HashService
        users_col = cls._db['users']
        
        # Check if judge exists
        judge = users_col.find_one({"userId": "ADMIN"})
        if not judge:
            users_col.insert_one({
                "userId": "ADMIN",
                "fullName": "Hon'ble Judge Mittal",
                "mobile": "9876543210",
                "serviceId": "J-MRT-2026",
                "role": "legal_authority",
                "courtName": "District Court Meerut",
                "passwordHash": HashService.hash_password("1234"),
                "createdAt": "2026-01-01T00:00:00Z"
            })
            
        # Check if citizen demo user exists
        citizen = users_col.find_one({"userId": "1234"})
        if not citizen:
            users_col.insert_one({
                "userId": "1234",
                "fullName": "Pratyaksh Mittal",
                "mobile": "9999988888",
                "serviceId": "MRT-2026-X",
                "role": "citizen",
                "passwordHash": HashService.hash_password("1234"),
                "createdAt": "2026-01-01T00:00:00Z"
            })

        # Pre-seed sample complaints for demonstration if empty
        complaints_col = cls._db['complaints']
        if complaints_col.count_documents({}) == 0:
            complaints_col.insert_one({
                "caseId": "NYA-MRT-4029",
                "userId": "1234",
                "fullName": "Pratyaksh Mittal",
                "mobile": "9999988888",
                "idType": "Aadhaar Card",
                "category": "Traffic Dispute",
                "description": "Challan issued erroneously at Begum Bridge Meerut on 14 August 2026. Dashcam and GPS log indicate green signal transition at timestamp.",
                "location": "Meerut, Uttar Pradesh",
                "status": "Under Review / जांच में",
                "createdAt": "2026-08-14T10:30:00Z",
                "updatedAt": "2026-08-14T10:30:00Z"
            })
            complaints_col.insert_one({
                "caseId": "NYA-MRT-3018",
                "userId": "1234",
                "fullName": "Pratyaksh Mittal",
                "mobile": "9999988888",
                "idType": "Aadhaar Card",
                "category": "Consumer Grievance",
                "description": "Defective electronic equipment delivered on 02 August 2026. Vendor denied replacement despite valid 1-year manufacturer warranty card.",
                "location": "Meerut, Uttar Pradesh",
                "status": "Approved & Verdict Passed",
                "judicialNotes": "Order passed under Consumer Protection Act 2019 (Section 35). Merchant directed to issue full refund within 14 business days.",
                "createdAt": "2026-08-02T14:15:00Z",
                "updatedAt": "2026-08-10T16:00:00Z"
            })


def get_db():
    return DatabaseManager.get_db()

# Collection accessors
def get_users_collection():
    return get_db()['users']

def get_complaints_collection():
    return get_db()['complaints']

def get_evidence_collection():
    return get_db()['evidence']

def get_evidence_analysis_collection():
    return get_db()['evidence_analysis']

def get_complaint_analysis_collection():
    return get_db()['complaint_analysis']

def get_correlation_analysis_collection():
    return get_db()['correlation_analysis']

def get_case_assessments_collection():
    return get_db()['case_assessments']

def get_hearings_collection():
    return get_db()['hearings']

def get_notifications_collection():
    return get_db()['notifications']

def get_audit_logs_collection():
    return get_db()['audit_logs']
