import os
import sys
import time
from pynetdicom import AE, evt, StoragePresentationContexts

# FORCE logs to appear immediately
sys.stdout.reconfigure(line_buffering=True)

print("Starting Custom PACS...", flush=True)

try:
    # 1. Setup Storage Folder
    os.makedirs("received_images", exist_ok=True)
    
    # 2. Define what to do when an image arrives
    def handle_store(event):
        ds = event.dataset
        ds.file_meta = event.file_meta
        filename = os.path.join("received_images", ds.SOPInstanceUID + ".dcm")
        ds.save_as(filename, write_like_original=False)
        print(f"Received Image: {filename}", flush=True)
        return 0x0000

    # 3. Start the Server
    ae = AE()
    ae.supported_contexts = StoragePresentationContexts
    
    print("Custom Python PACS is listening on port 9999...", flush=True)
    ae.start_server(('0.0.0.0', 9999), evt_handlers=[(evt.EVT_C_STORE, handle_store)])

except Exception as e:
    print(f"CRASH ERROR: {e}", flush=True)
    # Keep window open for 30 seconds if it crashes so we can read why
    time.sleep(30)