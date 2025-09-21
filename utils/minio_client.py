import boto3
import os
from botocore.exceptions import NoCredentialsError

S3_ENDPOINT = os.getenv("S3_ENDPOINT", "http://minio:9001")
S3_ACCESS_KEY = os.getenv("S3_ACCESS_KEY", "admin")
S3_SECRET_KEY = os.getenv("S3_SECRET_KEY", "password")
S3_BUCKET_NAME = os.getenv("S3_BUCKET_NAME", "images")
PUBLIC_MINIO_URL = os.getenv("PUBLIC_MINIO_URL", "https://localhost:9001")  

s3_client = boto3.client(
    "s3",
    endpoint_url=S3_ENDPOINT,
    aws_access_key_id=S3_ACCESS_KEY,
    aws_secret_access_key=S3_SECRET_KEY
)

def get_content_type(file_name):
    extension = file_name.lower().split('.')[-1]
    return {
        'jpg': 'image/jpeg',
        'jpeg': 'image/jpeg',
        'png': 'image/png',
    }.get(extension, 'application/octet-stream')

def upload_file_to_minio(file_data, file_name):
    try:
        content_type = get_content_type(file_name)
        s3_client.put_object(
            Bucket=S3_BUCKET_NAME,
            Key=file_name,
            Body=file_data,
            ContentType=content_type
        )
        # 👇 Используем публичный URL
        return f"{PUBLIC_MINIO_URL}/{S3_BUCKET_NAME}/{file_name}"
    except NoCredentialsError:
        print("Ошибка аутентификации в MinIO")
        return None
    except Exception as e:
        print(f"Ошибка при загрузке файла: {e}")
        return None
