import numpy as np
from PIL import Image
import os
from datetime import datetime

def generate_landslide_images(num_raw=30, num_processed=15):
    """Generate synthetic landslide images for testing."""
    
    # Create directories if they don't exist
    raw_dir = "data/raw/landslide"
    processed_dir = "data/processed/landslide"
    
    os.makedirs(raw_dir, exist_ok=True)
    os.makedirs(processed_dir, exist_ok=True)
    
    print(f"Generating {num_raw} raw landslide images...")
    # Generate raw images
    for i in range(num_raw):
        # Create a 256x256 RGB image with landslide-like patterns
        img_array = np.zeros((256, 256, 3), dtype=np.uint8)
        
        # Add terrain-like features
        y, x = np.meshgrid(np.linspace(0, 4, 256), np.linspace(0, 4, 256))
        
        # Create elevation map
        elevation = (100 * np.sin(x) * np.cos(y) + 128).astype(np.uint8)
        
        # Add slope/collapse patterns
        collapse_y = np.random.randint(50, 200)
        collapse_x = np.random.randint(50, 200)
        for dy in range(30):
            for dx in range(30):
                if (dy**2 + dx**2) < 400:
                    ny = collapse_y + dy
                    nx = collapse_x + dx
                    if 0 <= ny < 256 and 0 <= nx < 256:
                        elevation[ny, nx] = max(0, elevation[ny, nx] - 50)
        
        # Convert to RGB
        img_array[:,:,0] = elevation  # Red channel
        img_array[:,:,1] = elevation * 0.8  # Green channel
        img_array[:,:,2] = elevation * 0.6  # Blue channel
        
        # Add some noise
        noise = np.random.normal(0, 10, (256, 256, 3))
        img_array = np.clip(img_array + noise, 0, 255).astype(np.uint8)
        
        # Save image
        img = Image.fromarray(img_array)
        img.save(f"{raw_dir}/landslide_{i:04d}.jpg")
        
    print(f"✓ Generated {num_raw} raw images in {raw_dir}/")
    
    print(f"Generating {num_processed} processed landslide images...")
    # Generate processed images (smaller, with edge detection simulation)
    for i in range(num_processed):
        # Create 128x128 processed image
        img_array = np.zeros((128, 128, 3), dtype=np.uint8)
        
        y, x = np.meshgrid(np.linspace(0, 4, 128), np.linspace(0, 4, 128))
        elevation = (100 * np.sin(x) * np.cos(y) + 128).astype(np.uint8)
        
        # Add edge detection effect
        edges = np.abs(np.gradient(elevation.astype(float))[0]) * 2
        
        img_array[:,:,0] = np.clip(elevation + edges, 0, 255)
        img_array[:,:,1] = elevation
        img_array[:,:,2] = np.clip(elevation - edges, 0, 255)
        
        img = Image.fromarray(img_array)
        img.save(f"{processed_dir}/landslide_{i:04d}.jpg")
    
    print(f"✓ Generated {num_processed} processed images in {processed_dir}/")
    print(f"\nTotal images created:")
    print(f"  Raw: {num_raw}")
    print(f"  Processed: {num_processed}")
    print(f"  Total: {num_raw + num_processed}")

if __name__ == "__main__":
    generate_landslide_images()
