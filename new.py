#IMPORTING PACKAGES///////////////////////////////////////////////////////////////////////////
import cv2 as cv
import numpy as np
import pytesseract
from deskew import determine_skew
from imutils.perspective import four_point_transform

pytesseract.pytesseract.tesseract_cmd = "C:\\Program Files\\Tesseract-OCR\\tesseract.exe"

#SETTING CAPTURE DEVICE///////////////////////////////////////////////////////////////////////
capture = cv.VideoCapture(0)
# width, height = 1270, 720
# capture.set(cv.CAP_PROP_FRAME_WIDTH, width)
# capture.set(cv.CAP_PROP_FRAME_HEIGHT, height)

#DEFINING FUNCTIONS///////////////////////////////////////////////////////////////////////////
def imageprocessing(image):
    gray = cv.cvtColor(image, cv.COLOR_BGR2GRAY)
    deskewed = deskew(gray)
    return deskewed

#Scanning and processing frame for document contours
def scanandprocess(image):
    global documentcontour

    documentcontour = np.array([[0, 0], [width, 0], [width, height], [0, height]])
    grayscaled = cv.cvtColor(image, cv.COLOR_BGR2GRAY)
    adaptivethreshed = cv.adaptiveThreshold(grayscaled, 255, cv.ADAPTIVE_THRESH_MEAN_C, cv.THRESH_BINARY, 199, 5)
    adaptiveblurred = cv.adaptiveThreshold(adaptivethreshed, 255, cv.ADAPTIVE_THRESH_GAUSSIAN_C, cv.THRESH_BINARY, 199, 5)

    countours, _ = cv.findContours(adaptiveblurred, cv.RETR_LIST, cv.CHAIN_APPROX_SIMPLE)
    countours = sorted(countours, key=cv.contourArea, reverse=True)

    maxarea = 0
    for countour in countours:
        area = cv.contourArea(countour)
        if area > 1000:
            peri = cv.arcLength(countour, True)
            approx = cv.approxPolyDP(countour, 0.015 * peri, True)
            if area > maxarea and len(approx) == 4:
                documentcontour = approx
                maxarea = area

    cv.drawContours(image, [documentcontour], -1, (255, 0, 0), 3)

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
    #print(angle) -> For Debugging
    rotated = rotateImage(image, angle)
    return rotated

#MAIN LOOP///////////////////////////////////////////////////////////////////////////////////
frame_count = 0
while True:
    ret, frame = capture.read()

    # rotatedframe = cv.rotate(frame, cv.ROTATE_180)
    # repeatrotate = cv.rotate(rotatedframe, cv.ROTATE_90_CLOCKWISE)
    # scanandprocess(repeatrotate)
    # frame_count += 1
    cv.imshow('feed', frame)
    cv.waitKey(1)
    # if documentcontour is not None and len(documentcontour) == 4:
    #     warped = four_point_transform(repeatrotate, documentcontour.reshape(4, 2))
    #     # cv.imshow('warped', warped)
    #     processedimage = imageprocessing(warped)
    #     deskewedimg = deskew(processedimage)
    #     # cv.imshow('deskewed', deskewedimg)
    #     if frame_count % 100 == 0:
    #         newtext = pytesseract.image_to_string(deskewedimg)
    #         print(newtext)
    #         break
    # else:
    #     cv.imshow('feed', repeatrotate)

capture.release()
cv.destroyAllWindows()