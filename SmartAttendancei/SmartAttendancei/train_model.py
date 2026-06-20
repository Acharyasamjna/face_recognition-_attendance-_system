import os
import cv2
import face_recognition
import pickle
from sklearn import svm

# ---------------- DATASET PATH ----------------
path = 'dataset'

images = []
classNames = []

# ---------------- CHECK DATASET ----------------
if not os.path.exists(path):

    print("Dataset folder not found!")
    exit()

myList = os.listdir(path)

print("Loading images...")

# ---------------- LOAD IMAGES ----------------
for cl in myList:

    curImgPath = os.path.join(path, cl)

    if os.path.isdir(curImgPath):

        for img_name in os.listdir(curImgPath):

            img_path = os.path.join(
                curImgPath,
                img_name
            )

            img = cv2.imread(img_path)

            if img is not None:

                images.append(img)

                classNames.append(cl)

print(f"Total Images Loaded: {len(images)}")

# ---------------- ENCODING FUNCTION ----------------

def findEncodings(images, classNames):

    encodeList = []

    validClassNames = []

    for img, name in zip(images, classNames):

        try:

            # Convert BGR to RGB
            img = cv2.cvtColor(
                img,
                cv2.COLOR_BGR2RGB
            )

            # Resize image
            img = cv2.resize(
                img,
                (200, 200)
            )

            # Generate encodings
            encodes = face_recognition.face_encodings(img)

            if len(encodes) > 0:

                encodeList.append(encodes[0])

                validClassNames.append(name)

            else:

                print(
                    f"Face not detected for {name}"
                )

        except Exception as e:

            print(f"Error: {e}")

    return encodeList, validClassNames


# ---------------- TRAIN MODEL ----------------
print("Generating face encodings...")

encodeListKnown, classNames = findEncodings(
    images,
    classNames
)

print(
    f"Total Encodings Created: {len(encodeListKnown)}"
)
# ---------------- TRAIN SVM CLASSIFIER ----------------
classifier = svm.SVC(
    kernel='linear',
    probability=True
)

classifier.fit(
    encodeListKnown,
    classNames
)
# ---------------- CREATE MODELS FOLDER ----------------
if not os.path.exists("models"):

    os.makedirs("models")

# ---------------- SAVE MODEL ----------------
with open(
    "models/encodings.pkl",
    "wb"
) as f:

    pickle.dump(
        (
            encodeListKnown,
            classNames,
            classifier
        ),
        f
    )

print("Training Completed Successfully!")