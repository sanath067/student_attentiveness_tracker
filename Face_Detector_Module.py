import os
from collections import namedtuple

import cv2
import numpy as np

FACE_MODEL = os.path.join('predictor', 'face_detection_yunet_2023mar.onnx')
LANDMARK_MODEL = os.path.join('predictor', 'lbfmodel.yaml')

Point = namedtuple('Point', ['x', 'y'])


class Landmarks:
    """The 68 keypoints of a face, numbered in the same way as dlib's 68-point model"""

    def __init__(self, points):
        self.points = points

    def part(self, n):
        x, y = self.points[n]
        return Point(int(round(x)), int(round(y)))


class FaceDetector:

    def __init__(self, scale=0.5, min_confidence=0.7):
        """
        Finds the biggest face in a frame and its 68 keypoints, using OpenCV's YuNet face detector and
        LBF facial landmark model

        Parameters
        ----------
        scale: float
            Faces are searched in a copy of the frame resized by this factor, which is faster (default is 0.5)
        min_confidence: float (ranges from 0 to 1)
            Minimum confidence to accept a face (default is 0.7)
        """
        for model in (FACE_MODEL, LANDMARK_MODEL):
            if not os.path.exists(model):
                raise FileNotFoundError(f"{model} is missing. Run 'python download_model.py' first.")

        self.scale = scale
        self.face_detector = cv2.FaceDetectorYN.create(FACE_MODEL, '', (320, 240), min_confidence)
        self.landmark_detector = cv2.face.createFacemarkLBF()
        self.landmark_detector.loadModel(LANDMARK_MODEL)

    def get_landmarks(self, frame, gray):
        """
        Parameters
        ----------
        frame: numpy array
            BGR frame/image
        gray: numpy array
            The same frame/image in grayscale

        Returns
        --------
        landmarks: Landmarks
            Keypoints of the biggest face, or None if no face is found
        """
        small = cv2.resize(frame, None, fx=self.scale, fy=self.scale)
        self.face_detector.setInputSize((small.shape[1], small.shape[0]))
        _, faces = self.face_detector.detect(small)
        if faces is None:
            return None

        # take only the biggest face, and keep its bounding box inside of the frame
        x, y, w, h = max(faces, key=lambda face: face[2] * face[3])[:4] / self.scale
        left, top = max(int(x), 0), max(int(y), 0)
        right, bottom = min(int(x + w), frame.shape[1]), min(int(y + h), frame.shape[0])
        if right <= left or bottom <= top:
            return None

        box = np.array([[left, top, right - left, bottom - top]], dtype=np.int32)
        success, landmarks = self.landmark_detector.fit(gray, box)
        return Landmarks(landmarks[0][0]) if success else None
