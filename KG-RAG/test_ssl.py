import ssl
import socket
import certifi
import truststore
import sys

HOST = "363b69eb.databases.neo4j.io"
PORT = 7687

print("Python Version:", sys.version)
print("OpenSSL Version:", ssl.OPENSSL_VERSION)
print("Certificate Path:", certifi.where())

contexts = {
    "Python Default Certificate Store":
        ssl.create_default_context(),

    "Certifi Certificate Store":
        ssl.create_default_context(
            cafile=certifi.where()
        ),

    "Windows Certificate Store":
        truststore.SSLContext(
            ssl.PROTOCOL_TLS_CLIENT
        )
}

for name, context in contexts.items():

    print("\n" + "=" * 60)
    print("Testing:", name)
    print("=" * 60)

    try:

        with socket.create_connection(
            (HOST, PORT),
            timeout=15
        ) as sock:

            with context.wrap_socket(
                sock,
                server_hostname=HOST
            ) as secure_socket:

                print("SSL Connection: SUCCESS")
                print("TLS Version:", secure_socket.version())

    except ssl.SSLCertVerificationError as error:

        print("SSL Connection: FAILED")
        print("Verification Code:", error.verify_code)
        print("Verification Message:", error.verify_message)

    except Exception as error:

        print("Error Type:", type(error).__name__)
        print("Error Details:", str(error))