"""Amazon S3 Service for hospital SOP PDF management."""

import logging
import os
from pathlib import Path
from typing import List, Optional

import boto3
from botocore.exceptions import BotoCoreError, ClientError

from app.core.config import settings

logger = logging.getLogger(__name__)


class S3Service:
    """Service to handle document storage operations with Amazon S3."""

    def __init__(self):
        self.bucket_name = settings.s3_bucket_name
        self.aws_access_key_id = settings.aws_access_key_id
        self.aws_secret_access_key = settings.aws_secret_access_key
        self.region_name = settings.aws_region
        self._s3_client = None

    @property
    def client(self):
        """Lazy initialization of boto3 S3 client."""
        if self._s3_client is None:
            kwargs = {"region_name": self.region_name}
            if self.aws_access_key_id and self.aws_secret_access_key:
                kwargs["aws_access_key_id"] = self.aws_access_key_id
                kwargs["aws_secret_access_key"] = self.aws_secret_access_key

            self._s3_client = boto3.client("s3", **kwargs)
        return self._s3_client

    def is_configured(self) -> bool:
        """Check if AWS credentials and bucket are configured."""
        return bool(self.aws_access_key_id and self.aws_secret_access_key and self.bucket_name)

    def upload_document(self, file_path: str, object_name: Optional[str] = None) -> bool:
        """Upload a local PDF file to Amazon S3.

        Args:
            file_path: Path to the local file to upload.
            object_name: S3 object key. If not specified, file basename is used.

        Returns:
            bool: True if upload succeeded, False otherwise.
        """
        path = Path(file_path)
        if not path.exists():
            logger.error("File does not exist for upload: %s", file_path)
            return False

        if object_name is None:
            object_name = path.name

        if not self.is_configured():
            logger.warning(
                "AWS S3 credentials not fully configured. Staging file locally in '%s'.",
                settings.sop_documents_path,
            )
            dest = Path(settings.sop_documents_path) / path.name
            dest.parent.mkdir(parents=True, exist_ok=True)
            if path.resolve() != dest.resolve():
                dest.write_bytes(path.read_bytes())
            return True

        try:
            logger.info("Uploading '%s' to S3 bucket '%s' as '%s'", file_path, self.bucket_name, object_name)
            self.client.upload_file(str(path), self.bucket_name, object_name)
            return True
        except (BotoCoreError, ClientError) as e:
            logger.error("Failed to upload '%s' to S3: %s", file_path, e)
            return False

    def download_document(self, object_name: str, download_path: str) -> bool:
        """Download a document from S3 to a local path.

        Args:
            object_name: S3 object key to download.
            download_path: Destination local file path.

        Returns:
            bool: True if download succeeded, False otherwise.
        """
        target_path = Path(download_path)
        target_path.parent.mkdir(parents=True, exist_ok=True)

        if not self.is_configured():
            logger.warning("S3 not configured. Attempting to copy from local sop_documents_path.")
            source_local = Path(settings.sop_documents_path) / object_name
            if source_local.exists():
                if source_local.resolve() != target_path.resolve():
                    target_path.write_bytes(source_local.read_bytes())
                return True
            logger.error("Local file '%s' not found for fallback download.", source_local)
            return False

        try:
            logger.info("Downloading S3 object '%s' from bucket '%s' to '%s'", object_name, self.bucket_name, download_path)
            self.client.download_file(self.bucket_name, object_name, str(target_path))
            return True
        except (BotoCoreError, ClientError) as e:
            logger.error("Failed to download '%s' from S3: %s", object_name, e)
            return False

    def list_documents(self) -> List[str]:
        """List PDF document keys stored in S3 bucket.

        Returns:
            List[str]: List of object key names in S3 bucket.
        """
        if not self.is_configured():
            logger.info("S3 not configured. Listing local files in '%s'.", settings.sop_documents_path)
            local_dir = Path(settings.sop_documents_path)
            if not local_dir.exists():
                return []
            return [f.name for f in local_dir.glob("*.pdf")]

        try:
            logger.info("Listing objects in S3 bucket '%s'", self.bucket_name)
            response = self.client.list_objects_v2(Bucket=self.bucket_name)
            if "Contents" not in response:
                return []
            return [obj["Key"] for obj in response["Contents"] if obj["Key"].lower().endswith(".pdf")]
        except (BotoCoreError, ClientError) as e:
            logger.error("Failed to list objects in S3 bucket '%s': %s", self.bucket_name, e)
            return []

    def download_all_documents(self, target_dir: str) -> List[str]:
        """Download all PDFs from S3 bucket into a target directory.

        Args:
            target_dir: Local destination directory.

        Returns:
            List[str]: List of downloaded local file paths.
        """
        dest_dir = Path(target_dir)
        dest_dir.mkdir(parents=True, exist_ok=True)
        document_keys = self.list_documents()
        downloaded_paths = []

        for key in document_keys:
            dest_file = dest_dir / Path(key).name
            if self.download_document(key, str(dest_file)):
                downloaded_paths.append(str(dest_file))

        return downloaded_paths


s3_service = S3Service()
