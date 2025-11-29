import sys
import subprocess
import os
import datetime

# ==========================================
# 1. AUTO-INSTALLER (Ensures libraries exist)
# ==========================================
def install(package):
    try:
        __import__(package)
    except ImportError:
        print(f"Installing {package}...")
        subprocess.check_call([sys.executable, "-m", "pip", "install", package])

install("pydicom")
install("numpy")

import numpy as np
import pydicom
from pydicom.dataset import Dataset, FileDataset
from pydicom.uid import ExplicitVRLittleEndian, generate_uid
# FIX: The correct import for pydicom 3.0+
from pydicom.uid import CTImageStorage 

# ==========================================
# 2. IMAGE GENERATOR
# ==========================================
def create_valid_dicom(filename, patient_name, patient_id):
    print(f"Generating Image for: {filename}...")
    
    # Create a 512x512 black background (0)
    arr = np.zeros((512, 512), dtype=np.uint16)
    
    # Draw a White Square (30000) in the middle
    arr[100:400, 100:400] = 30000 
    
    # Draw a Gray Circle (15000) pattern for contrast
    y, x = np.ogrid[:512, :512]
    mask = (x - 256)**2 + (y - 256)**2 <= 50**2
    arr[mask] = 15000

    study_uid = generate_uid()
    series_uid = generate_uid()
    sop_instance_uid = generate_uid()

    file_meta = Dataset()
    file_meta.MediaStorageSOPClassUID = CTImageStorage
    file_meta.MediaStorageSOPInstanceUID = sop_instance_uid
    file_meta.ImplementationClassUID = '1.2.3.4'
    file_meta.TransferSyntaxUID = ExplicitVRLittleEndian

    ds = FileDataset(filename, {}, file_meta=file_meta, preamble=b"\0" * 128)
    
    # --- METADATA ---
    ds.PatientName = patient_name
    ds.PatientID = patient_id
    ds.StudyInstanceUID = study_uid
    ds.SeriesInstanceUID = series_uid
    ds.SOPInstanceUID = sop_instance_uid
    ds.SOPClassUID = CTImageStorage
    ds.StudyDate = datetime.datetime.now().strftime('%Y%m%d')
    ds.Modality = 'CT'
    ds.SeriesNumber = 1
    ds.InstanceNumber = 1
    
    # --- PIXEL DATA CONFIG ---
    ds.Rows = 512
    ds.Columns = 512
    ds.PhotometricInterpretation = "MONOCHROME2"
    ds.SamplesPerPixel = 1
    ds.BitsAllocated = 16
    ds.BitsStored = 16
    ds.HighBit = 15
    ds.PixelRepresentation = 0
    ds.PixelData = arr.tobytes()
    
    # --- CRITICAL FIX FOR VISIBILITY ---
    # These tags tell the viewer what brightness to use by default.
    # Center = Middle of our data (15000)
    # Width = Full range of our data (30000)
    ds.WindowCenter = "15000"
    ds.WindowWidth = "30000"

    ds.save_as(filename)

# ==========================================
# 3. RUNNER
# ==========================================
if not os.path.exists("dicom_files"):
    os.mkdir("dicom_files")

for i in range(1, 11):
    create_valid_dicom(f"dicom_files/patient_{i}.dcm", f"TestPatient^{i}", f"ID_{i}")

print("\nSUCCESS! 10 VALID DICOM files with VISIBLE IMAGES created.")