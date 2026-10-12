import cv2
import numpy as np
import torch

TARGET_SIZE = (224, 224)

# Same ImageNet normalization stats used during training (see
# train_model.py) — the model expects input scaled this exact way.
IMAGENET_MEAN = np.array([0.485, 0.456, 0.406], dtype=np.float32)
IMAGENET_STD = np.array([0.229, 0.224, 0.225], dtype=np.float32)


def decode_image_bytes(image_bytes: bytes):
    """Decode raw uploaded bytes into an OpenCV (BGR) image array.
    Raises ValueError if the bytes aren't a valid image."""
    np_array = np.frombuffer(image_bytes, np.uint8)
    image = cv2.imdecode(np_array, cv2.IMREAD_COLOR)

    if image is None:
        raise ValueError("Could not decode image. Is this a valid image file?")

    return image


def preprocess_for_model(image_bytes: bytes) -> torch.Tensor:
    """Decode, resize, and normalize an uploaded image into the exact
    tensor format our trained PyTorch models expect.

    IMPORTANT: OpenCV decodes images in BGR color order, but the models
    were trained on images loaded via PIL/torchvision (RGB order). We
    explicitly convert BGR -> RGB here. Skipping this would silently
    feed the model color-swapped images and produce wrong predictions
    without raising any error.
    """
    image = decode_image_bytes(image_bytes)
    image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
    image = cv2.resize(image, TARGET_SIZE)

    image = image.astype(np.float32) / 255.0
    image = (image - IMAGENET_MEAN) / IMAGENET_STD

    # (H, W, C) -> (C, H, W), then add a batch dimension of size 1.
    tensor = torch.from_numpy(image).permute(2, 0, 1).unsqueeze(0).float()
    return tensor