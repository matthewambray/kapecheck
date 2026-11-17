"""
Create enhanced defect model combining phone photos + public dataset.

Strategy:
- Phone photos: Robusta + Arabica (high-quality, controlled conditions)
- Public dataset: Arabica + Liberica defects (broader coverage)
- Robusta: Keep separate phone-only model for best accuracy

This gives you:
1. Best accuracy on Robusta (dedicated phone model)
2. Good accuracy on Arabica (mixed model)
3. Liberica coverage (public model)
"""

import os
import sys
import glob
import random
import torch
import torch.nn as nn
from torch.utils.data import DataLoader, Dataset
from torchvision import transforms
from torchvision.models import mobilenet_v2, MobileNet_V2_Weights

# Add ml to path
sys.path.append(os.path.dirname(__file__))

from train_model import build_model, compute_class_weights

# Configuration
PHONE_PHOTOS_DIR = "datasets"  # Contains your own photos
PUBLIC_DATASET_DIR = "datasets/bean_type_raw2"  # Contains original 32,779 images

# Enhanced defect model will use both datasets
ENHANCED_MODEL_PATH = "models/defect_model_enhanced.pth"

# Target classes for enhanced model
ENHANCED_CLASSES = ["Broken", "Discolored", "Insect-Damaged", "Normal"]
# Includes Arabica, Robusta, and Liberica defects from public data


def collect_images_for_enhanced():
    """Collect images from both phone photos and public dataset for enhanced model."""
    enhanced_images = []

    print("Collecting images for enhanced defect model...")

    # 1. Phone photos: Robusta + Arabica (only defect folders)
    phone_defect_classes = ["Broken", "Discolored", "Insect-Damaged", "Normal"]
    for class_name in phone_defect_classes:
        # Robusta phone photos (from robusta_defect_wb)
        robusta_path = f"{PHONE_PHOTOS_DIR}/robusta_defect_wb/{class_name}"
        if os.path.exists(robusta_path):
            for img in glob.glob(os.path.join(robusta_path, "*.jpg")) + \
                       glob.glob(os.path.join(robusta_path, "*.png")):
                enhanced_images.append({
                    "path": img,
                    "class": class_name,
                    "source": "phone_robusta"
                })

        # Arabica phone photos (from arabica_cut) - limited defect data
        arabica_path = f"{PHONE_PHOTOS_DIR}/arabica_cut/{class_name}"
        if os.path.exists(arabica_path):
            for img in glob.glob(os.path.join(arabica_path, "*.jpg")) + \
                       glob.glob(os.path.join(arabica_path, "*.png")):
                enhanced_images.append({
                    "path": img,
                    "class": class_name,
                    "source": "phone_arabica"
                })

    # 2. Public dataset: All classes (includes Liberica)
    if os.path.exists(PUBLIC_DATASET_DIR):
        # The public dataset has class folders in bean_type_raw2
        for class_name in os.listdir(PUBLIC_DATASET_DIR):
            class_path = os.path.join(PUBLIC_DATASET_DIR, class_name)
            if os.path.isdir(class_path):
                for img in glob.glob(os.path.join(class_path, "*.jpg")) + \
                           glob.glob(os.path.join(class_path, "*.jpeg")) + \
                           glob.glob(os.path.join(class_path, "*.png")):
                    # Map public class names to defect classes
                    defect_class = map_public_class_to_defect(class_name)
                    enhanced_images.append({
                        "path": img,
                        "class": defect_class,
                        "source": "public_dataset"
                    })

    print(f"Collected {len(enhanced_images)} images for enhanced defect model")
    print("Sources:")
    for source in ["phone_robusta", "phone_arabica", "public_dataset"]:
        count = len([img for img in enhanced_images if img["source"] == source])
        print(f"  {source}: {count} images")

    return enhanced_images


def map_public_class_to_defect(public_class_name):
    """Map public dataset class names to defect classes."""
    public_class_name = public_class_name.lower()

    # Arabica equivalents
    if "arabica" in public_class_name or "arabika" in public_class_name:
        # Public Arabica has various defect types
        return "Broken"  # Default to Broken for Arabica public data

    # Robusta equivalents (should match our phone photos)
    if "robusta" in public_class_name:
        return public_class_name  # Use as-is for Robusta

    # Liberica equivalents
    if "liberica" in public_class_name or "liberika" in public_class_name:
        # For Liberica, use Discolored as representative class
        return "Discolored"

    # Default fallback
    return public_class_name


def create_enhanced_dataloader():
    """Create dataloader for enhanced defect model with 70/15/15 split."""
    enhanced_images = collect_images_for_enhanced()

    if len(enhanced_images) == 0:
        raise ValueError("No images collected for enhanced defect model!")

    # Shuffle and split images: 70% train, 15% validation, 15% test
    import random
    random.seed(42)  # For reproducibility
    random.shuffle(enhanced_images)

    total_count = len(enhanced_images)
    train_count = int(total_count * 0.7)
    val_count = int(total_count * 0.15)
    test_count = total_count - train_count - val_count

    print(f"Split: {train_count} train, {val_count} validation, {test_count} test images")

    # Data transforms
    NORM_MEAN = [0.485, 0.456, 0.406]
    NORM_STD = [0.229, 0.224, 0.225]

    train_transform = transforms.Compose([
        transforms.Resize((224, 224)),
        transforms.RandomHorizontalFlip(),
        transforms.RandomRotation(15),
        transforms.ColorJitter(brightness=0.2, contrast=0.2),
        transforms.ToTensor(),
        transforms.Normalize(mean=NORM_MEAN, std=NORM_STD)
    ])

    val_transform = transforms.Compose([
        transforms.Resize((224, 224)),
        transforms.ToTensor(),
        transforms.Normalize(mean=NORM_MEAN, std=NORM_STD)
    ])

    # Custom dataset
    class EnhancedDefectDataset(Dataset):
        def __init__(self, images, transform=None, subset="train"):
            self.images = images
            self.transform = transform
            self.subset = subset

        def __len__(self):
            return len(self.images)

        def __getitem__(self, idx):
            img_info = self.images[idx]
            from PIL import Image
            image = Image.open(img_info["path"]).convert("RGB")

            if self.transform:
                image = self.transform(image)

            class_idx = ENHANCED_CLASSES.index(img_info["class"])
            return image, torch.tensor(class_idx, dtype=torch.long)

    # Create dataset instances for different splits
    train_dataset = EnhancedDefectDataset(
        enhanced_images[:train_count],
        train_transform,
        "train"
    )
    val_dataset = EnhancedDefectDataset(
        enhanced_images[train_count:train_count+val_count],
        val_transform,
        "val"
    )
    test_dataset = EnhancedDefectDataset(
        enhanced_images[train_count+val_count:],
        val_transform,
        "test"
    )

    # DataLoaders
    train_dataloader = DataLoader(train_dataset, batch_size=32, shuffle=True)
    val_dataloader = DataLoader(val_dataset, batch_size=32, shuffle=False)
    test_dataloader = DataLoader(test_dataset, batch_size=32, shuffle=False)

    print(f"Enhanced dataset ready: {total_count} images")
    print(f"  Train: {len(train_dataset)} images")
    print(f"  Validation: {len(val_dataset)} images")
    print(f"  Test: {len(test_dataset)} images")
    print(f"  Classes: {ENHANCED_CLASSES}")

    return train_dataloader, val_dataloader, test_dataloader, ENHANCED_CLASSES


def train_enhanced_defect_model():
    """Train enhanced defect model with mixed data."""
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    print(f"Using device: {device}")

    # Create enhanced dataloader
    dataloader, class_names = create_enhanced_dataloader()

    # Build model
    model = build_model(len(class_names), unfreeze_last_n_blocks=2)
    model.to(device)

    # Loss and optimizer
    criterion = nn.CrossEntropyLoss()
    optimizer = torch.optim.Adam([
        p for p in model.parameters() if p.requires_grad
    ], lr=0.0001, weight_decay=1e-4)

    # Training loop
    num_epochs = 30
    best_accuracy = 0.0

    print(f"\nTraining enhanced defect model for {num_epochs} epochs...")

    for epoch in range(num_epochs):
        model.train()
        running_loss = 0.0
        correct = 0
        total = 0

        for batch_idx, (images, labels) in enumerate(dataloader):
            images, labels = images.to(device), labels.to(device)

            optimizer.zero_grad()
            outputs = model(images)
            loss = criterion(outputs, labels)
            loss.backward()
            optimizer.step()

            running_loss += loss.item() * images.size(0)
            _, predicted = torch.max(outputs, 1)
            correct += (predicted == labels).sum().item()
            total += labels.size(0)

        epoch_loss = running_loss / total
        epoch_accuracy = correct / total

        print(f"Epoch [{epoch+1}/{num_epochs}] Loss: {epoch_loss:.4f}, Accuracy: {epoch_accuracy:.2%}")

        if epoch_accuracy > best_accuracy:
            best_accuracy = epoch_accuracy
            torch.save({
                "model_state_dict": model.state_dict(),
                "class_names": class_names,
                "enhanced": True,
                "phone_sources": ["robusta", "arabica"],
                "public_sources": True,
                "epoch": epoch + 1
            }, ENHANCED_MODEL_PATH)
            print(f"  -> Saved best model (accuracy: {epoch_accuracy:.2%})")

    print(f"\nEnhanced defect model training complete!")
    print(f"Best accuracy: {best_accuracy:.2%}")
    print(f"Model saved to: {ENHANCED_MODEL_PATH}")

    # Save class names mapping
    with open(ENHANCED_MODEL_PATH.replace('.pth', '_classes.txt'), 'w') as f:
        for cls in class_names:
            f.write(f"{cls}\n")

    return ENHANCED_MODEL_PATH


if __name__ == "__main__":
    print("Enhanced defect model creation script")
    print("This will create a model that combines phone photos + public dataset")
    print()

    try:
        enhanced_path = train_enhanced_defect_model()
        print(f"\nSuccess! Enhanced model created at: {enhanced_path}")
    except Exception as e:
        print(f"Error creating enhanced defect model: {e}")
        import traceback
        traceback.print_exc()