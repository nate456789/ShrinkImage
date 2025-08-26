# Image Size Reducer Script

This Python script automatically finds all images in a `source` folder, reduces their file size to be just under 5 MB, and saves the new, smaller images into an `output` folder.

## Prerequisites

Before you begin, make sure you have Python and the `Pillow` library installed. Your MacBook Pro comes with Python, but you'll likely need to install Pillow.

1.  **Open the Terminal app** on your Mac (you can find it in `Applications/Utilities/` or by searching with Spotlight).

2.  **Install the Pillow library** by running this command:
    ```bash
    pip3 install Pillow
    ```

## Step-by-Step Instructions

### Step 1: Set Up Your Folders

1.  Create a main project folder on your computer (e.g., on your Desktop, name it `image_reducer`).
2.  Inside this folder, create another folder named `source`.
3.  Save the `reduce_images.py` script inside the main project folder.

Your structure should look like this:

```
/image_reducer/
├── reduce_images.py
└── source/
```

### Step 2: Add Your Images

Place all the images you want to resize into the `source` folder. The script supports common formats like `.jpg`, `.jpeg`, and `.png`.

### Step 3: Run the Script

1.  **Open the Terminal app**.

2.  **Navigate to your project folder**. For example, if you created it on your Desktop, type the following command and press Enter:
    ```bash
    cd ~/Desktop/image_reducer
    ```

3.  **Run the Python script** with this command:
    ```bash
    python3 reduce_images.py
    ```

### Step 4: Find Your Reduced Images

The script will now process each image. You will see progress updates in the Terminal.

Once it's finished, a new folder called `output` will be created inside your project folder. All the resized images will be inside it, each with the same name as the original.

The final folder structure will be:
```
/image_reducer/
├── reduce_images.py
├── source/
│   ├── image1.jpg
│   └── another_image.png
└── output/
    ├── image1.jpg
    └── another_image.png
```

---
### Script Code

For reference, here is the full code for `reduce_images.py`.

```python
import os
import glob
from PIL import Image

def reduce_image_size(input_image_path, output_image_path, target_size_mb=5):
    """
    Reduces an image's file size to be just under a target size in megabytes.
    """
    target_size_bytes = target_size_mb * 1024 * 1024
    
    try:
        # Check original file size first
        original_size = os.path.getsize(input_image_path)
        if original_size < target_size_bytes:
            print(f"  - Skipping: '{os.path.basename(input_image_path)}' is already under {target_size_mb} MB.")
            # If we skip, we should still copy the file to the output directory
            import shutil
            shutil.copy(input_image_path, output_image_path)
            return

        img = Image.open(input_image_path)
        original_format = img.format
        temp_img = img.copy()

        # Handle RGBA to RGB conversion for JPEGs
        if original_format in ['JPEG', 'JPG'] and temp_img.mode == 'RGBA':
            temp_img = temp_img.convert('RGB')
        
        # 1. Try reducing JPEG quality first
        if original_format in ['JPEG', 'JPG']:
            quality = 90
            while quality > 10:
                from io import BytesIO
                buffer = BytesIO()
                temp_img.save(buffer, format='JPEG', quality=quality, optimize=True)
                
                if buffer.tell() < target_size_bytes:
                    with open(output_image_path, 'wb') as f:
                        f.write(buffer.getvalue())
                    print(f"  - Success: Reduced to {round(buffer.tell() / (1024*1024), 2)} MB by adjusting quality.")
                    return
                quality -= 5

        # 2. If quality reduction is not enough or not a JPEG, start resizing
        reduction_factor = 0.9
        while temp_img.width > 100 and temp_img.height > 100:
            new_width = int(temp_img.width * reduction_factor)
            new_height = int(temp_img.height * reduction_factor)
            temp_img = temp_img.resize((new_width, new_height), Image.LANCZOS)
            
            from io import BytesIO
            buffer = BytesIO()
            save_format = original_format if original_format in ['JPEG', 'JPG', 'PNG'] else 'PNG'

            # Handle RGBA to RGB conversion for saving as JPEG
            if save_format == 'JPEG' and temp_img.mode == 'RGBA':
                temp_img_to_save = temp_img.convert('RGB')
            else:
                temp_img_to_save = temp_img

            if save_format == 'JPEG':
                temp_img_to_save.save(buffer, format='JPEG', quality=85, optimize=True)
            else: # For PNG and other formats
                temp_img_to_save.save(buffer, format=save_format, optimize=True)

            if buffer.tell() < target_size_bytes:
                with open(output_image_path, 'wb') as f:
                    f.write(buffer.getvalue())
                print(f"  - Success: Reduced to {round(buffer.tell() / (1024*1024), 2)} MB by resizing.")
                return

        print(f"  - Failed: Could not reduce '{os.path.basename(input_image_path)}' under {target_size_mb} MB.")

    except Exception as e:
        print(f"  - Error processing '{os.path.basename(input_image_path)}': {e}")


if __name__ == "__main__":
    # Define source and output directories relative to the script's location
    source_folder = "source"
    output_folder = "output"
    
    # Create output folder if it doesn't exist
    if not os.path.exists(output_folder):
        os.makedirs(output_folder)
        print(f"Created directory: {output_folder}")
        
    # Find all supported image files in the source folder
    image_extensions = ('*.jpg', '*.jpeg', '*.png')
    image_paths = []
    for ext in image_extensions:
        image_paths.extend(glob.glob(os.path.join(source_folder, ext)))

    if not image_paths:
        print(f"No images found in the '{source_folder}' directory. Please add images and try again.")
    else:
        print(f"Found {len(image_paths)} images to process...")

        # Process each image
        for img_path in image_paths:
            file_name = os.path.basename(img_path)
            output_path = os.path.join(output_folder, file_name)
            
            print(f"\nProcessing '{file_name}'...")
            reduce_image_size(img_path, output_path)
            
        print("\nAll images have been processed.")
```