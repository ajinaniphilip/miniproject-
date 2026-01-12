
import sys
print(f"Python: {sys.version}")
try:
    import tensorflow as tf
    print(f"TensorFlow version: {tf.__version__}")
    print(f"TF file: {tf.__file__}")
except ImportError as e:
    print(f"Failed to import tensorflow: {e}")

try:
    from tensorflow import keras
    print("Imported tensorflow.keras successfully")
except ImportError as e:
    print(f"Failed to import tensorflow.keras: {e}")

try:
    from tensorflow.keras.applications import ResNet50
    print("Imported ResNet50 successfully")
except ImportError as e:
    print(f"Failed to import ResNet50: {e}")
