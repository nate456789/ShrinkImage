import os
import glob
from PIL import Image

def reduce_image_size(input_image_path, output_image_path, target_size_mb=3):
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

        # Handle RGBA to RGB conversion for JPEGs which don't support transparency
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
    # Using glob for case-insensitivity might require [jJ][pP][gG] on some systems,
    # but this approach is cleaner and works on macOS/Linux.
    image_extensions = ('*.jpg', '*.jpeg', '*.png', '*.JPG', '*.JPEG', '*.PNG')
    image_paths = []
    for ext in image_extensions:
        image_paths.extend(glob.glob(os.path.join(source_folder, ext)))

    # Remove duplicates if extensions like JPG and jpg match the same file
    image_paths = list(set(image_paths))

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