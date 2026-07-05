import os
import json
import logging
import asyncio
from datetime import datetime
from bson import ObjectId
import motor.motor_asyncio
import redis
from app.config import settings

logger = logging.getLogger("smartagri.db")
logging.basicConfig(level=logging.INFO)

# Global clients
db_client = None
db = None
redis_client = None

# Local Fallback Store Paths (inside a scratch/local_db folder)
BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
FALLBACK_DIR = os.path.join(BASE_DIR, "fallback_db")
os.makedirs(FALLBACK_DIR, exist_ok=True)

class MockCursor:
    def __init__(self, data):
        self.data = data
    async def to_list(self, length=None):
        if length:
            return self.data[:length]
        return self.data

class MockCollection:
    def __init__(self, name):
        self.name = name
        self.file_path = os.path.join(FALLBACK_DIR, f"{name}.json")
        if not os.path.exists(self.file_path):
            with open(self.file_path, "w") as f:
                json.dump([], f)

    def _read(self):
        try:
            with open(self.file_path, "r") as f:
                return json.load(f)
        except Exception:
            return []

    def _write(self, data):
        try:
            with open(self.file_path, "w") as f:
                json.dump(data, f, default=str, indent=2)
        except Exception as e:
            logger.error(f"Error writing mock DB file {self.name}: {e}")

    async def insert_one(self, document):
        data = self._read()
        if "_id" not in document:
            document["_id"] = str(ObjectId())
        elif isinstance(document["_id"], ObjectId):
            document["_id"] = str(document["_id"])
        
        # Serialize datetime fields
        for k, v in document.items():
            if isinstance(v, datetime):
                document[k] = v.isoformat()
                
        data.append(document)
        self._write(data)
        
        class InsertResult:
            inserted_id = document["_id"]
        return InsertResult()

    async def find_one(self, filter, *args, **kwargs):
        data = self._read()
        for doc in data:
            match = True
            for k, v in filter.items():
                if k == "_id" and isinstance(v, ObjectId):
                    v = str(v)
                if doc.get(k) != v:
                    match = False
                    break
            if match:
                return doc
        return None

    def find(self, filter=None, *args, **kwargs):
        filter = filter or {}
        data = self._read()
        results = []
        for doc in data:
            match = True
            for k, v in filter.items():
                if k == "_id" and isinstance(v, ObjectId):
                    v = str(v)
                if doc.get(k) != v:
                    match = False
                    break
            if match:
                results.append(doc)
        
        # Sort if necessary (optional mock implementation)
        return MockCursor(results)

    async def update_one(self, filter, update, upsert=False, *args, **kwargs):
        data = self._read()
        set_fields = update.get("$set", {})
        push_fields = update.get("$push", {})
        
        # Serialize datetime fields
        for k, v in set_fields.items():
            if isinstance(v, datetime):
                set_fields[k] = v.isoformat()

        updated_count = 0
        matched = False
        for doc in data:
            match = True
            for k, v in filter.items():
                if k == "_id" and isinstance(v, ObjectId):
                    v = str(v)
                if doc.get(k) != v:
                    match = False
                    break
            if match:
                matched = True
                for sk, sv in set_fields.items():
                    doc[sk] = sv
                for pk, pv in push_fields.items():
                    if pk not in doc:
                        doc[pk] = []
                    # handle array list push
                    if isinstance(doc[pk], list):
                        if isinstance(pv, dict) and "$each" in pv:
                            for item in pv["$each"]:
                                if isinstance(item, datetime):
                                    item = item.isoformat()
                                doc[pk].append(item)
                        else:
                            if isinstance(pv, datetime):
                                pv = pv.isoformat()
                            doc[pk].append(pv)
                updated_count = 1
                break
                
        if not matched and upsert:
            new_doc = filter.copy()
            for sk, sv in set_fields.items():
                new_doc[sk] = sv
            for pk, pv in push_fields.items():
                new_doc[pk] = [pv]
            await self.insert_one(new_doc)
            updated_count = 1
            
        self._write(data)
        
        class UpdateResult:
            modified_count = updated_count
            matched_count = 1 if matched else 0
        return UpdateResult()

    async def delete_one(self, filter, *args, **kwargs):
        data = self._read()
        original_len = len(data)
        data = [doc for doc in data if not all(doc.get(k) == (str(v) if k == "_id" and isinstance(v, ObjectId) else v) for k, v in filter.items())]
        self._write(data)
        
        class DeleteResult:
            deleted_count = original_len - len(data)
        return DeleteResult()

    async def count_documents(self, filter=None, *args, **kwargs):
        filter = filter or {}
        data = self._read()
        count = 0
        for doc in data:
            match = True
            for k, v in filter.items():
                if k == "_id" and isinstance(v, ObjectId):
                    v = str(v)
                if doc.get(k) != v:
                    match = False
                    break
            if match:
                count += 1
        return count

class MockDatabase:
    def __init__(self):
        self.collections = {}
    def __getitem__(self, name):
        if name not in self.collections:
            self.collections[name] = MockCollection(name)
        return self.collections[name]

class MockRedis:
    def __init__(self):
        self.store = {}
    def get(self, key):
        return self.store.get(key)
    def set(self, key, value, ex=None):
        self.store[key] = value
        return True
    def delete(self, key):
        if key in self.store:
            del self.store[key]
            return True
        return False
    def flushall(self):
        self.store.clear()
        return True

async def init_db():
    global db_client, db, redis_client
    
    # Try connecting to MongoDB
    try:
        logger.info(f"Connecting to MongoDB at: {settings.MONGO_URI}")
        db_client = motor.motor_asyncio.AsyncIOMotorClient(settings.MONGO_URI, serverSelectionTimeoutMS=2000)
        # Test connection
        await db_client.server_info()
        db = db_client[settings.MONGO_DB_NAME]
        logger.info("Successfully connected to MongoDB!")
    except Exception as e:
        logger.warning(f"MongoDB connection failed: {e}. Falling back to Local JSON Database Store.")
        db = MockDatabase()
        
    # Try connecting to Redis
    try:
        logger.info(f"Connecting to Redis at: {settings.REDIS_HOST}:{settings.REDIS_PORT}")
        redis_client = redis.Redis(
            host=settings.REDIS_HOST,
            port=settings.REDIS_PORT,
            password=settings.REDIS_PASSWORD,
            socket_connect_timeout=2,
            decode_responses=True
        )
        redis_client.ping()
        logger.info("Successfully connected to Redis!")
    except Exception as e:
        logger.warning(f"Redis connection failed: {e}. Falling back to in-memory Cache Store.")
        redis_client = MockRedis()
