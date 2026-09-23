import cv2
import numpy as np

# The size a CNN model typically expects for MobileNetV2-based
# transfer learning. Not used by anything yet, but this is the
# actual pipeline the future model will plug into.
TARGET_SIZE = (224, 224)


def preprocess_image_bytes(image_bytes: bytes):
    """Decode raw uploaded image bytes with OpenCV and resize them.

    Returns the processed image as a NumPy array. Raises ValueError
    if the bytes don't decode into a valid image (e.g. a corrupted
    file, or something that isn't actually an image despite its
    file extension).
    """
    np_array = np.frombuffer(image_bytes, np.uint8)
    image = cv2.imdecode(np_array, cv2.IMREAD_COLOR)

    if image is None:
        raise ValueError("Could not decode image. Is this a valid image file?")

    resized = cv2.resize(image, TARGET_SIZE)
    return resized