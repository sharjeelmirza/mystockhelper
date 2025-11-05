import asyncio

# Create a main event loop BEFORE importing ib_insync
try:
    loop = asyncio.get_event_loop()
except RuntimeError:
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)

# Now import ib_insync
from ib_insync import IB

# Connect to IB Gateway / TWS
ib = IB()
host = '127.0.0.1'
port = 7497
client_id = 1

try:
    ib.connect(host, port, clientId=client_id)
    if ib.isConnected():
        print("✅ Successfully connected to IB Gateway!")
    else:
        print("❌ Connection failed.")
finally:
    ib.disconnect()
