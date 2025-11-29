import os
import sys
import subprocess
import datetime
from pathlib import Path

# ==========================================
# 1. AUTO-INSTALLER (Pillow is needed for JPEGs)
# ==========================================
def install(package):
    try:
        __import__(package)
    except ImportError:
        print(f"Installing {package}...")
        subprocess.check_call([sys.executable, "-m", "pip", "install", package])

install("pydicom")
install("numpy")
install("PIL") # PIL is the name for Pillow

import pydicom
from pydicom.dataset import Dataset, FileDataset
from pydicom.uid import ExplicitVRLittleEndian, generate_uid, SecondaryCaptureImageStorage
from PIL import Image
import numpy as np

# ==========================================
# 2. CONVERTER FUNCTION
# ==========================================
def convert_to_dicom(image_path, output_folder, index):
    filename = Path(image_path).stem
    print(f"Converting {filename}...")

    # Open image and convert to Grayscale (L)
    try:
        img = Image.open(image_path).convert('L')
    except Exception as e:
        print(f"Skipping {filename}: {e}")
        return

    # Resize to 512x512 to ensure compatibility with all viewers
    img = img.resize((512, 512))
    np_image = np.array(img)

    # Create DICOM Metadata
    ds = Dataset()
    ds.is_little_endian = True
    ds.is_implicit_VR = False
    
    # Standard UIDs
    ds.SOPClassUID = SecondaryCaptureImageStorage
    ds.SOPInstanceUID = generate_uid()
    ds.StudyInstanceUID = generate_uid()
    ds.SeriesInstanceUID = generate_uid()

    # Patient Data (We make this up to look professional)
    ds.PatientName = f"RealXRay^{index}"
    ds.PatientID = f"ID_{index}"
    ds.StudyDate = datetime.datetime.now().strftime('%Y%m%d')
    ds.Modality = 'OT' # Other
    ds.SeriesNumber = 1
    ds.InstanceNumber = 1

    # Image Tech Specs
    ds.Rows = 512
    ds.Columns = 512
    ds.PhotometricInterpretation = "MONOCHROME2"
    ds.SamplesPerPixel = 1
    ds.BitsAllocated = 8
    ds.BitsStored = 8
    ds.HighBit = 7
    ds.PixelRepresentation = 0
    ds.PixelData = np_image.tobytes()

    # Meta Header
    meta = Dataset()
    meta.MediaStorageSOPClassUID = ds.SOPClassUID
    meta.MediaStorageSOPInstanceUID = ds.SOPInstanceUID
    meta.ImplementationClassUID = "1.2.3.4"
    meta.TransferSyntaxUID = ExplicitVRLittleEndian
    ds.file_meta = meta
    ds.preamble = b"\0" * 128

    # Save
    out_path = os.path.join(output_folder, f"patient_{index}_{filename}.dcm")
    ds.save_as(out_path, write_like_original=False)
    print(f"Saved: {out_path}")

# ==========================================
# 3. RUNNER
# ==========================================
input_folder = "raw_images"
output_folder = "dicom_files"

if not os.path.exists(output_folder):
    os.mkdir(output_folder)

# Find all JPG/PNG images
images = list(Path(input_folder).glob("*.jpg")) + list(Path(input_folder).glob("*.png")) + list(Path(input_folder).glob("*.jpeg"))

if not images:
    print("No images found! Make sure you created the 'raw_images' folder and put your pictures inside.")
else:
    for i, img_path in enumerate(images, 1):
        convert_to_dicom(img_path, output_folder, i)
    print("\nSUCCESS! Ready to upload.")