
try:
    import tensorflow as tf
    print("Tensorflow imported successfully")
except ImportError as e:
    print(f"Tensorflow import failed: {e}")

try:
    from tensorflow.keras.applications import ResNet50
    print("ResNet50 imported successfully from tensorflow.keras")
except ImportError as e:
    print(f"ResNet50 import failed: {e}")
