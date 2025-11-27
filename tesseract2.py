#IMPORTING PACKAGES///////////////////////////////////////////////////////////////////////////
import cv2 as cv
import numpy as np
import pytesseract
import argparse
import os
from deskew import determine_skew

#DECLARING VARIABLES//////////////////////////////////////////////////////////////////////////
parser = argparse.ArgumentParser()
parser.add_argument('-i', '--image', required=True, help='Path to the input image')
args = parser.parse_args()
img = args.image

#DEFINING FUNCTIONS///////////////////////////////////////////////////////////////////////////
def find_image(filename, search_path="C:\\"):
    for root, dirs, files in os.walk(search_path):
        if filename in files:
            return os.path.join(root, filename)
    return None

# Rotate the image around its center
def rotateImage(cvImage, angle: float):
    newImage = cvImage.copy()
    (h, w) = newImage.shape[:2]
    center = (w // 2, h // 2)
    M = cv.getRotationMatrix2D(center, angle, 1.0)
    newImage = cv.warpAffine(newImage, M, (w, h), flags=cv.INTER_CUBIC, borderMode=cv.BORDER_REPLICATE)
    return newImage

#Deskewing the image using rotateImage() based on the calculated skew angle
def deskew(image):
    angle = determine_skew(image)
    print(angle)
    rotated = rotateImage(image, angle)
    return rotated

#Rescaling and changing the color model
def preprocessing(image):
    #rescaling the image
    rescaledimg = cv.resize(image, None, fx=1, fy=1)
    #converting the image into grayscale
    grayscaledimg = cv.cvtColor(rescaledimg, cv.COLOR_BGR2GRAY)
    return grayscaledimg

#MAIN LOOP///////////////////////////////////////////////////////////////////////////////////
image_path = find_image(img, 'C:\\')
image = cv.imread(image_path)
if image is None:
    raise FileNotFoundError(f"Could not read image file: {img}")
deskewedimg = deskew(image)
processedimg = preprocessing(deskewedimg)
text = pytesseract.image_to_string(processedimg)
print(text)
cv.imshow('rescaled image', processedimg)
cv.waitKey(0)