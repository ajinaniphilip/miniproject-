import tensorflow as tf
from tensorflow.keras.preprocessing.image import ImageDataGenerator
from tensorflow.keras.applications import MobileNetV2
from tensorflow.keras.layers import AveragePooling2D, Dropout, Flatten, Dense, Input
from tensorflow.keras.models import Model
from tensorflow.keras.optimizers import Adam
from tensorflow.keras.applications.mobilenet_v2 import preprocess_input
import matplotlib.pyplot as plt
import os

def train_model():
    # --- Configuration ---
    INIT_LR = 1e-4
    EPOCHS = 20
    BS = 32
    DIRECTORY = "data"
    CATEGORIES = ["autistic", "non_autistic"]
    MODEL_NAME = "autism_model.h5"

    print(f"[INFO] Checking for data in '{DIRECTORY}'...")
    if not os.path.exists(DIRECTORY):
        print(f"[ERROR] Directory '{DIRECTORY}' not found. Please create 'data/autistic' and 'data/non_autistic' folders.")
        return

    # Count images
    total_files = 0
    for category in CATEGORIES:
        path = os.path.join(DIRECTORY, category)
        if not os.path.exists(path):
             print(f"[ERROR] Directory '{path}' not found.")
             return
        files = os.listdir(path)
        count = len(files)
        print(f" - Found {count} images in {category}")
        total_files += count

    if total_files == 0:
        print("[ERROR] No images found. Please add images to the folders.")
        return

    # --- Data Augmentation ---
    print("[INFO] Setting up data augmentation...")
    train_datagen = ImageDataGenerator(
        rotation_range=20,
        zoom_range=0.15,
        width_shift_range=0.2,
        height_shift_range=0.2,
        shear_range=0.15,
        horizontal_flip=True,
        fill_mode="nearest",
        validation_split=0.2, # Use 20% for validation
        preprocessing_function=preprocess_input # MobileNetV2 expects specific preprocessing (-1 to 1)
    )

    # Note: If we use preprocess_input, we don't need 'rescale=1./255' in the generator usually, 
    # but for MobileNetV2 it handles it. 
    # However, the user asked for "rescale 1/255" in the app. 
    # MobileNetV2 preprocess_input converts to [-1, 1].
    # Standard 1/255 converts to [0, 1].
    # To keep it simple and consistent with the user's specific request for the APP (divide by 255),
    # we should ideally use that. But Transfer Learning models expect their specific preprocessing.
    # I will stick to the user's request for the APP (1/255) and thus train with rescale=1/255
    # and NOT use preprocess_input, or I adapt the app.
    # The user EXPLICITLY asked the app to "divide by 255.0". So I should train with that too.
    
    train_datagen_simple = ImageDataGenerator(
        rescale=1./255,
        rotation_range=20,
        zoom_range=0.15,
        width_shift_range=0.2,
        height_shift_range=0.2,
        shear_range=0.15,
        horizontal_flip=True,
        fill_mode="nearest",
        validation_split=0.2
    )

    print("[INFO] Loading data...")
    train_generator = train_datagen_simple.flow_from_directory(
        DIRECTORY,
        target_size=(224, 224),
        batch_size=BS,
        class_mode="binary",
        subset="training",
        classes=CATEGORIES
    )

    validation_generator = train_datagen_simple.flow_from_directory(
        DIRECTORY,
        target_size=(224, 224),
        batch_size=BS,
        class_mode="binary",
        subset="validation",
        classes=CATEGORIES
    )

    # --- Model Architecture (MobileNetV2 Transfer Learning) ---
    print("[INFO] Building model...")
    base_model = MobileNetV2(
        weights="imagenet",
        include_top=False,
        input_tensor=Input(shape=(224, 224, 3))
    )

    # Freeze the base model layers
    for layer in base_model.layers:
        layer.trainable = False

    # Add custom head
    head_model = base_model.output
    head_model = AveragePooling2D(pool_size=(7, 7))(head_model)
    head_model = Flatten(name="flatten")(head_model)
    head_model = Dense(128, activation="relu")(head_model)
    head_model = Dropout(0.5)(head_model)
    head_model = Dense(1, activation="sigmoid")(head_model) # Binary classification

    model = Model(inputs=base_model.input, outputs=head_model)

    # Compile
    print("[INFO] Compiling model...")
    opt = Adam(learning_rate=INIT_LR)
    model.compile(loss="binary_crossentropy", optimizer=opt, metrics=["accuracy"])

    # --- Training ---
    print("[INFO] Training model (this may take a while)...")
    history = model.fit(
        train_generator,
        steps_per_epoch=train_generator.samples // BS,
        validation_data=validation_generator,
        validation_steps=validation_generator.samples // BS,
        epochs=EPOCHS
    )

    # --- Save Model ---
    print(f"[INFO] Saving model to {MODEL_NAME}...")
    model.save(MODEL_NAME)
    print("[INFO] Done!")

    # Optional: Plot history
    # acc = history.history['accuracy']
    # val_acc = history.history['val_accuracy']
    # loss = history.history['loss']
    # val_loss = history.history['val_loss']
    # epochs_range = range(EPOCHS)
    
    # plt.figure(figsize=(8, 8))
    # plt.subplot(1, 2, 1)
    # plt.plot(epochs_range, acc, label='Training Accuracy')
    # plt.plot(epochs_range, val_acc, label='Validation Accuracy')
    # plt.legend(loc='lower right')
    # plt.title('Training and Validation Accuracy')
    
    # plt.subplot(1, 2, 2)
    # plt.plot(epochs_range, loss, label='Training Loss')
    # plt.plot(epochs_range, val_loss, label='Validation Loss')
    # plt.legend(loc='upper right')
    # plt.title('Training and Validation Loss')
    # plt.savefig('training_plot.png')

if __name__ == "__main__":
    train_model()
