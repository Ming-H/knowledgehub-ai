"""
Milvus vector store implementation.
"""

from typing import Any, Dict, List, Optional

from pymilvus import (
    Collection,
    CollectionSchema,
    DataType,
    FieldSchema,
    MilvusClient,
    connections,
    utility,
)

from config.logging import get_logger
from config.settings import settings
from src.rag.vectorstores.base import BaseVectorStore, SearchResult, VectorRecord

logger = get_logger(__name__)


class MilvusVectorStore(BaseVectorStore):
    """
    Milvus vector store implementation.

    Provides high-performance vector storage and retrieval using Milvus.
    """

    def __init__(
        self,
        collection_name: str,
        dimension: int,
        host: Optional[str] = None,
        port: Optional[int] = None,
        index_type: str = "IVF_FLAT",
        metric_type: str = "COSINE",
        nlist: int = 1024,
    ):
        """
        Initialize Milvus vector store.

        Args:
            collection_name: Name of the collection
            dimension: Dimension of the vectors
            host: Milvus server host
            port: Milvus server port
            index_type: Type of index to create
            metric_type: Distance metric type
            nlist: Number of clusters for IVF index
        """
        super().__init__(collection_name, dimension)

        self.host = host or settings.MILVUS_HOST
        self.port = port or settings.MILVUS_PORT
        self.index_type = index_type
        self.metric_type = metric_type
        self.nlist = nlist

        self._collection: Optional[Collection] = None
        self._connected = False

    async def _connect(self) -> None:
        """Establish connection to Milvus server."""
        if self._connected:
            return

        try:
            connections.connect(
                alias="default",
                host=self.host,
                port=self.port,
            )
            self._connected = True
            logger.info(f"Connected to Milvus at {self.host}:{self.port}")
        except Exception as e:
            logger.error(f"Failed to connect to Milvus: {e}")
            raise

    async def create_collection(self, **kwargs) -> None:
        """
        Create a new collection.

        Args:
            **kwargs: Additional parameters (index_type, metric_type, nlist)
        """
        await self._connect()

        # Override defaults with kwargs
        index_type = kwargs.get("index_type", self.index_type)
        metric_type = kwargs.get("metric_type", self.metric_type)
        nlist = kwargs.get("nlist", self.nlist)

        # Check if collection already exists
        if utility.has_collection(self.collection_name):
            logger.warning(f"Collection {self.collection_name} already exists")
            self._collection = Collection(self.collection_name)
            return

        # Define schema
        fields = [
            FieldSchema(
                name="id",
                dtype=DataType.VARCHAR,
                max_length=100,
                is_primary=True,
                auto_id=False,
            ),
            FieldSchema(
                name="vector",
                dtype=DataType.FLOAT_VECTOR,
                dim=self.dimension,
            ),
            FieldSchema(
                name="content",
                dtype=DataType.VARCHAR,
                max_length=65535,
            ),
            FieldSchema(
                name="doc_id",
                dtype=DataType.VARCHAR,
                max_length=100,
            ),
            FieldSchema(
                name="kb_id",
                dtype=DataType.VARCHAR,
                max_length=100,
            ),
            FieldSchema(
                name="metadata",
                dtype=DataType.JSON,
            ),
        ]

        schema = CollectionSchema(
            fields=fields,
            description=f"Knowledge base collection: {self.collection_name}",
        )

        # Create collection
        self._collection = Collection(
            name=self.collection_name,
            schema=schema,
        )

        # Create index
        index_params = {
            "metric_type": metric_type,
            "index_type": index_type,
            "params": {"nlist": nlist},
        }

        self._collection.create_index(
            field_name="vector",
            index_params=index_params,
        )

        logger.info(f"Created collection {self.collection_name} with index type {index_type}")

    async def delete_collection(self) -> None:
        """Delete the collection."""
        await self._connect()

        if utility.has_collection(self.collection_name):
            utility.drop_collection(self.collection_name)
            logger.info(f"Deleted collection {self.collection_name}")

        self._collection = None

    async def collection_exists(self) -> bool:
        """
        Check if the collection exists.

        Returns:
            True if collection exists
        """
        await self._connect()
        return utility.has_collection(self.collection_name)

    async def insert(
        self,
        records: List[VectorRecord],
        **kwargs,
    ) -> List[str]:
        """
        Insert vectors into the collection.

        Args:
            records: List of vector records to insert

        Returns:
            List of inserted record IDs
        """
        await self._connect()

        if not self._collection:
            self._collection = Collection(self.collection_name)

        # Prepare data
        ids = []
        vectors = []
        contents = []
        doc_ids = []
        kb_ids = []
        metadatas = []

        for record in records:
            ids.append(record.id)
            vectors.append(record.vector)
            contents.append(record.content or "")
            doc_ids.append(record.metadata.get("doc_id", ""))
            kb_ids.append(record.metadata.get("kb_id", ""))
            metadatas.append(record.metadata)

        # Insert data
        data = [ids, vectors, contents, doc_ids, kb_ids, metadatas]

        try:
            result = self._collection.insert(data)
            self._collection.flush()

            logger.info(f"Inserted {len(ids)} records into {self.collection_name}")
            return ids

        except Exception as e:
            logger.error(f"Failed to insert records: {e}")
            raise

    async def delete(
        self,
        ids: Optional[List[str]] = None,
        filter_expr: Optional[str] = None,
    ) -> int:
        """
        Delete vectors from the collection.

        Args:
            ids: List of record IDs to delete
            filter_expr: Filter expression for conditional deletion

        Returns:
            Number of deleted records
        """
        await self._connect()

        if not self._collection:
            self._collection = Collection(self.collection_name)

        try:
            if ids:
                expr = f'id in {ids}'
            elif filter_expr:
                expr = filter_expr
            else:
                return 0

            result = self._collection.delete(expr)
            self._collection.flush()

            deleted_count = result.delete_count if hasattr(result, 'delete_count') else len(ids or [])
            logger.info(f"Deleted {deleted_count} records from {self.collection_name}")
            return deleted_count

        except Exception as e:
            logger.error(f"Failed to delete records: {e}")
            raise

    async def search(
        self,
        query_vector: List[float],
        top_k: int = 10,
        filter_expr: Optional[str] = None,
        **kwargs,
    ) -> List[SearchResult]:
        """
        Search for similar vectors.

        Args:
            query_vector: Query vector
            top_k: Number of results to return
            filter_expr: Filter expression for results

        Returns:
            List of search results
        """
        await self._connect()

        if not self._collection:
            self._collection = Collection(self.collection_name)

        # Load collection to memory
        self._collection.load()

        # Build search parameters
        search_params = {
            "metric_type": self.metric_type,
            "params": {"nprobe": 10},
        }

        try:
            results = self._collection.search(
                data=[query_vector],
                anns_field="vector",
                param=search_params,
                limit=top_k,
                expr=filter_expr,
                output_fields=["content", "doc_id", "kb_id", "metadata"],
            )

            # Parse results
            search_results = []
            for hits in results:
                for hit in hits:
                    result = SearchResult(
                        id=hit.id,
                        score=hit.score,
                        metadata=hit.entity.get("metadata", {}),
                        content=hit.entity.get("content"),
                    )
                    search_results.append(result)

            return search_results

        except Exception as e:
            logger.error(f"Search failed: {e}")
            raise

    async def get_by_ids(
        self,
        ids: List[str],
    ) -> List[VectorRecord]:
        """
        Get records by IDs.

        Args:
            ids: List of record IDs

        Returns:
            List of vector records
        """
        await self._connect()

        if not self._collection:
            self._collection = Collection(self.collection_name)

        self._collection.load()

        try:
            expr = f'id in {ids}'
            results = self._collection.query(
                expr=expr,
                output_fields=["vector", "content", "doc_id", "kb_id", "metadata"],
            )

            records = []
            for result in results:
                record = VectorRecord(
                    id=result["id"],
                    vector=result["vector"],
                    content=result.get("content"),
                    metadata=result.get("metadata", {}),
                )
                records.append(record)

            return records

        except Exception as e:
            logger.error(f"Failed to get records by IDs: {e}")
            raise

    async def count(self, filter_expr: Optional[str] = None) -> int:
        """
        Count records in the collection.

        Args:
            filter_expr: Filter expression

        Returns:
            Number of records
        """
        await self._connect()

        if not self._collection:
            self._collection = Collection(self.collection_name)

        self._collection.load()

        try:
            if filter_expr:
                results = self._collection.query(
                    expr=filter_expr,
                    output_fields=["count(*)"],
                )
                return len(results)
            else:
                return self._collection.num_entities

        except Exception as e:
            logger.error(f"Failed to count records: {e}")
            raise
