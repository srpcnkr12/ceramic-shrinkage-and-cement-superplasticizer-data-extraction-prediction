#!/usr/bin/env python3
"""
Extract high-quality figure images from PDFs for Graph2Table testing
Optimized for 1MB limit and PNG/JPG format
"""

import os
import fitz
import json
from PIL import Image
import io
from typing import List, Dict, Any

class FigureExtractor:
    """Extract figures from PDFs optimized for Graph2Table service"""

    def __init__(self):
        self.output_dir = "extracted_figures_for_graph2table"
        self.max_size_mb = 1.0  # Graph2Table limit
        self.target_formats = ['PNG', 'JPG']

    def setup_output_directory(self):
        """Create output directory if it doesn't exist"""
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)
            print(f"Created directory: {self.output_dir}")

    def extract_figures_from_pdf(self, pdf_path: str, max_pages: int = 5) -> List[Dict[str, Any]]:
        """Extract figures as high-quality images optimized for Graph2Table"""
        figures = []

        try:
            doc = fitz.open(pdf_path)
            pdf_name = os.path.splitext(os.path.basename(pdf_path))[0]

            print(f"Processing: {pdf_name}")
            print(f"Total pages: {len(doc)}")

            for page_num in range(min(max_pages, len(doc))):
                page = doc.load_page(page_num)

                # Method 1: Extract embedded images (figures)
                images = page.get_images()

                for img_idx, img in enumerate(images):
                    try:
                        # Get image data
                        xref = img[0]
                        base_image = doc.extract_image(xref)
                        image_bytes = base_image["image"]
                        image_ext = base_image["ext"]

                        # Create filename
                        filename = f"{pdf_name}_page{page_num+1}_fig{img_idx+1}.{image_ext}"
                        filepath = os.path.join(self.output_dir, filename)

                        # Check size and optimize if needed
                        optimized_bytes = self._optimize_image_for_graph2table(image_bytes, image_ext)

                        if optimized_bytes:
                            with open(filepath, 'wb') as f:
                                f.write(optimized_bytes)

                            size_mb = len(optimized_bytes) / (1024 * 1024)

                            figures.append({
                                'pdf_name': pdf_name,
                                'page': page_num + 1,
                                'figure_index': img_idx + 1,
                                'filename': filename,
                                'filepath': filepath,
                                'size_mb': round(size_mb, 3),
                                'format': image_ext.upper(),
                                'extraction_method': 'embedded_image'
                            })

                            print(f"  Extracted: {filename} ({size_mb:.3f} MB)")

                    except Exception as e:
                        print(f"  Error extracting image {img_idx}: {e}")
                        continue

                # Method 2: Render page as image (for graphs drawn with vectors)
                try:
                    # High resolution for better quality
                    matrix = fitz.Matrix(3.0, 3.0)  # 3x zoom for quality
                    pix = page.get_pixmap(matrix=matrix)
                    img_data = pix.tobytes("png")

                    # Optimize for Graph2Table
                    optimized_data = self._optimize_image_for_graph2table(img_data, "png")

                    if optimized_data:
                        filename = f"{pdf_name}_page{page_num+1}_rendered.png"
                        filepath = os.path.join(self.output_dir, filename)

                        with open(filepath, 'wb') as f:
                            f.write(optimized_data)

                        size_mb = len(optimized_data) / (1024 * 1024)

                        figures.append({
                            'pdf_name': pdf_name,
                            'page': page_num + 1,
                            'figure_index': 'full_page',
                            'filename': filename,
                            'filepath': filepath,
                            'size_mb': round(size_mb, 3),
                            'format': 'PNG',
                            'extraction_method': 'page_render'
                        })

                        print(f"  Rendered: {filename} ({size_mb:.3f} MB)")

                except Exception as e:
                    print(f"  Error rendering page {page_num}: {e}")
                    continue

            doc.close()
            return figures

        except Exception as e:
            print(f"Error processing PDF {pdf_path}: {e}")
            return []

    def _optimize_image_for_graph2table(self, image_bytes: bytes, original_format: str) -> bytes:
        """Optimize image for Graph2Table requirements"""
        try:
            # Load image
            image = Image.open(io.BytesIO(image_bytes))

            # Convert to RGB if needed
            if image.mode in ['RGBA', 'P']:
                image = image.convert('RGB')

            # Check original size
            original_size = len(image_bytes) / (1024 * 1024)

            if original_size <= self.max_size_mb:
                # Size is already good, just ensure proper format
                output = io.BytesIO()
                format_to_use = 'PNG' if original_format.lower() in ['png'] else 'JPEG'
                image.save(output, format=format_to_use, quality=95, optimize=True)
                return output.getvalue()

            # Need to reduce size
            quality = 95
            width, height = image.size

            while True:
                # Try current quality
                output = io.BytesIO()
                image.save(output, format='JPEG', quality=quality, optimize=True)

                size_mb = len(output.getvalue()) / (1024 * 1024)

                if size_mb <= self.max_size_mb:
                    return output.getvalue()

                # Reduce quality or resize
                if quality > 70:
                    quality -= 10
                else:
                    # Resize image
                    scale = 0.9
                    new_width = int(width * scale)
                    new_height = int(height * scale)
                    image = image.resize((new_width, new_height), Image.Resampling.LANCZOS)
                    width, height = new_width, new_height
                    quality = 95

                # Safety check
                if width < 500 or height < 500:
                    print(f"    Warning: Image too small after optimization")
                    break

            return output.getvalue()

        except Exception as e:
            print(f"    Error optimizing image: {e}")
            return None

    def extract_from_all_papers(self, papers_dir: str = "downloaded_superplasticizer_papers") -> Dict[str, Any]:
        """Extract figures from all papers for Graph2Table testing"""

        self.setup_output_directory()

        if not os.path.exists(papers_dir):
            print(f"Papers directory not found: {papers_dir}")
            return {}

        pdf_files = [f for f in os.listdir(papers_dir) if f.endswith('.pdf')]

        if not pdf_files:
            print("No PDF files found")
            return {}

        print(f"Found {len(pdf_files)} PDF files")

        all_figures = []
        summary = {
            'total_pdfs': len(pdf_files),
            'total_figures': 0,
            'successful_pdfs': 0,
            'figures_by_pdf': {},
            'extraction_methods': {
                'embedded_image': 0,
                'page_render': 0
            },
            'size_distribution': {
                'under_500kb': 0,
                'under_1mb': 0,
                'exactly_1mb': 0
            }
        }

        for pdf_file in pdf_files[:3]:  # Test first 3 papers
            pdf_path = os.path.join(papers_dir, pdf_file)

            print(f"\\n{'='*50}")
            print(f"Processing: {pdf_file}")
            print(f"{'='*50}")

            figures = self.extract_figures_from_pdf(pdf_path, max_pages=3)

            if figures:
                all_figures.extend(figures)
                summary['successful_pdfs'] += 1
                summary['figures_by_pdf'][pdf_file] = len(figures)

                for fig in figures:
                    summary['extraction_methods'][fig['extraction_method']] += 1

                    size_mb = fig['size_mb']
                    if size_mb < 0.5:
                        summary['size_distribution']['under_500kb'] += 1
                    elif size_mb < 1.0:
                        summary['size_distribution']['under_1mb'] += 1
                    else:
                        summary['size_distribution']['exactly_1mb'] += 1

            else:
                print(f"  No figures extracted from {pdf_file}")

        summary['total_figures'] = len(all_figures)

        # Save results
        results = {
            'summary': summary,
            'extracted_figures': all_figures
        }

        with open(os.path.join(self.output_dir, 'extraction_results.json'), 'w') as f:
            json.dump(results, f, indent=2)

        # Generate instructions
        self._generate_graph2table_instructions(all_figures)

        return results

    def _generate_graph2table_instructions(self, figures: List[Dict]):
        """Generate instructions for using Graph2Table"""

        instructions = f"""
# GRAPH2TABLE TEST INSTRUCTIONS

## 📊 EXTRACTED FIGURES: {len(figures)}

## 🚀 TESTING STEPS:

1. **Go to**: https://graph2table.com/
2. **Sign up** for free account (3 credits/day)
3. **Test these high-priority figures**:

"""

        # Recommend best candidates
        candidates = sorted(figures, key=lambda x: x['size_mb'])[:10]

        for i, fig in enumerate(candidates, 1):
            instructions += f"""
### Test {i}: {fig['filename']}
   - **File**: {fig['filepath']}
   - **Size**: {fig['size_mb']} MB
   - **Type**: {fig['extraction_method']}
   - **Page**: {fig['page']}

"""

        instructions += """
## 📋 WHAT TO CHECK:

1. **Upload success** - Does it accept the file?
2. **Detection quality** - Does it detect axes and data?
3. **Data accuracy** - Are the extracted values correct?
4. **CSV output** - Is the format usable?
5. **Processing time** - How long does it take?

## 📊 REPORT BACK:

For each test, note:
- ✅/❌ Success
- Accuracy rating (1-10)
- Any issues
- CSV quality

## 💡 IF SUCCESSFUL:
- We can automate with API
- Batch process all figures
- Integrate with our pipeline

"""

        with open(os.path.join(self.output_dir, 'GRAPH2TABLE_INSTRUCTIONS.md'), 'w') as f:
            f.write(instructions)

        print(f"\\n📋 Instructions saved: {self.output_dir}/GRAPH2TABLE_INSTRUCTIONS.md")

def main():
    """Extract figures for Graph2Table testing"""
    extractor = FigureExtractor()

    print("🎯 Extracting figures for Graph2Table testing...")
    results = extractor.extract_from_all_papers()

    if results:
        summary = results['summary']
        print(f"\\n📊 EXTRACTION SUMMARY:")
        print(f"   Total PDFs processed: {summary['total_pdfs']}")
        print(f"   Successful PDFs: {summary['successful_pdfs']}")
        print(f"   Total figures extracted: {summary['total_figures']}")
        print(f"   Embedded images: {summary['extraction_methods']['embedded_image']}")
        print(f"   Rendered pages: {summary['extraction_methods']['page_render']}")

        print(f"\\n💾 FILES READY FOR GRAPH2TABLE:")
        print(f"   Directory: extracted_figures_for_graph2table/")
        print(f"   Instructions: GRAPH2TABLE_INSTRUCTIONS.md")

        print("\\n🚀 NEXT: Follow instructions to test Graph2Table service!")

    else:
        print("❌ No figures extracted")

if __name__ == "__main__":
    main()