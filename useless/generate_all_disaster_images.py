import numpy as np
from PIL import Image
import os

def generate_disaster_images():
    """Generate synthetic disaster images for all categories."""
    
    disaster_types = ['cyclone', 'earthquake', 'flood']
    num_raw = 30
    num_processed = 15
    
    for disaster in disaster_types:
        raw_dir = f"data/raw/{disaster}"
        processed_dir = f"data/processed/{disaster}"
        
        os.makedirs(raw_dir, exist_ok=True)
        os.makedirs(processed_dir, exist_ok=True)
        
        print(f"\nGenerating {num_raw} raw {disaster} images...")
        
        for i in range(num_raw):
            img_array = np.zeros((256, 256, 3), dtype=np.uint8)
            
            if disaster == 'cyclone':
                # Circular swirling pattern
                y, x = np.meshgrid(np.linspace(-1, 1, 256), np.linspace(-1, 1, 256))
                r = np.sqrt(x**2 + y**2)
                theta = np.arctan2(y, x)
                
                # Create swirl pattern
                pattern = (100 * np.sin(10 * theta + 5 * r) * np.exp(-r) + 128)
                img_array[:,:,0] = np.clip(pattern, 0, 255).astype(np.uint8)  # Red
                img_array[:,:,1] = np.clip(pattern * 0.7, 0, 255).astype(np.uint8)  # Green
                img_array[:,:,2] = np.clip(pattern * 0.5, 0, 255).astype(np.uint8)  # Blue
                
            elif disaster == 'earthquake':
                # Crack patterns
                y, x = np.meshgrid(np.linspace(0, 4, 256), np.linspace(0, 4, 256))
                
                # Create fault-like lines
                pattern = (100 * np.sin(x) * np.cos(y) + 128).astype(np.uint8)
                
                # Add cracks
                for _ in range(3):
                    crack_start = np.random.randint(0, 256)
                    crack_angle = np.random.uniform(0, np.pi)
                    for j in range(100):
                        cx = int(crack_start + j * np.cos(crack_angle)) % 256
                        cy = int(50 + j * np.sin(crack_angle)) % 256
                        if 0 <= cx < 256 and 0 <= cy < 256:
                            pattern[cy, cx] = max(0, pattern[cy, cx] - 80)
                
                img_array[:,:,0] = pattern  # Red
                img_array[:,:,1] = pattern  # Green
                img_array[:,:,2] = pattern  # Blue
                
            elif disaster == 'flood':
                # Water/inundation pattern
                y, x = np.meshgrid(np.linspace(0, 4, 256), np.linspace(0, 4, 256))
                
                # Water waves
                pattern = (100 * np.sin(x + y) * np.cos(x - y) + 128).astype(np.uint8)
                
                img_array[:,:,0] = np.clip(pattern * 0.5, 0, 255).astype(np.uint8)  # Red (less)
                img_array[:,:,1] = np.clip(pattern * 0.8, 0, 255).astype(np.uint8)  # Green
                img_array[:,:,2] = np.clip(pattern, 0, 255).astype(np.uint8)  # Blue (more)
            
            # Add noise
            noise = np.random.normal(0, 10, (256, 256, 3))
            img_array = np.clip(img_array.astype(float) + noise, 0, 255).astype(np.uint8)
            
            img = Image.fromarray(img_array)
            img.save(f"{raw_dir}/{disaster}_{i:04d}.jpg")
        
        print(f"✓ Generated {num_raw} raw {disaster} images")
        
        print(f"Generating {num_processed} processed {disaster} images...")
        
        for i in range(num_processed):
            img_array = np.zeros((128, 128, 3), dtype=np.uint8)
            
            if disaster == 'cyclone':
                y, x = np.meshgrid(np.linspace(-1, 1, 128), np.linspace(-1, 1, 128))
                r = np.sqrt(x**2 + y**2)
                theta = np.arctan2(y, x)
                pattern = (100 * np.sin(10 * theta + 5 * r) * np.exp(-r) + 128)
                img_array[:,:,0] = np.clip(pattern, 0, 255).astype(np.uint8)
                img_array[:,:,1] = np.clip(pattern * 0.7, 0, 255).astype(np.uint8)
                img_array[:,:,2] = np.clip(pattern * 0.5, 0, 255).astype(np.uint8)
                
            elif disaster == 'earthquake':
                y, x = np.meshgrid(np.linspace(0, 4, 128), np.linspace(0, 4, 128))
                pattern = (100 * np.sin(x) * np.cos(y) + 128).astype(np.uint8)
                img_array[:,:,0] = pattern
                img_array[:,:,1] = pattern
                img_array[:,:,2] = pattern
                
            elif disaster == 'flood':
                y, x = np.meshgrid(np.linspace(0, 4, 128), np.linspace(0, 4, 128))
                pattern = (100 * np.sin(x + y) * np.cos(x - y) + 128).astype(np.uint8)
                img_array[:,:,0] = np.clip(pattern * 0.5, 0, 255).astype(np.uint8)
                img_array[:,:,1] = np.clip(pattern * 0.8, 0, 255).astype(np.uint8)
                img_array[:,:,2] = np.clip(pattern, 0, 255).astype(np.uint8)
            
            img = Image.fromarray(img_array)
            img.save(f"{processed_dir}/{disaster}_{i:04d}.jpg")
        
        print(f"✓ Generated {num_processed} processed {disaster} images")
    
    print("\n" + "="*50)
    print("SUMMARY - All Disaster Images Generated:")
    print("="*50)
    for disaster in disaster_types:
        print(f"\n{disaster.upper()}:")
        raw_count = len(os.listdir(f"data/raw/{disaster}"))
        processed_count = len(os.listdir(f"data/processed/{disaster}"))
        print(f"  Raw: {raw_count}")
        print(f"  Processed: {processed_count}")
        print(f"  Total: {raw_count + processed_count}")
    
    total = sum(
        len(os.listdir(f"data/raw/{d}")) + len(os.listdir(f"data/processed/{d}"))
        for d in disaster_types
    )
    print(f"\nGRAND TOTAL: {total} images")

if __name__ == "__main__":
    generate_disaster_images()
