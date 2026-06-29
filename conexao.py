import psycopg2

def conectar():
    return psycopg2.connect(
        host="ep-nameless-darkness-acgtmncl-pooler.sa-east-1.aws.neon.tech",
        database="neondb",
        user="neondb_owner",
        password="npg_aTV3GFtWB8Yr",
        port="5432",
        sslmode="require"
    )