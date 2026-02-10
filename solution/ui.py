#!/usr/bin/env python3
"""
Simple GUI

A Tkinter-based interface for processing allergen test forms.
Allows users to load images, adjust parameters, and view results.
"""

import tkinter as tk
from tkinter import ttk, filedialog, scrolledtext, messagebox
import threading
import os
import json
from process_scan import process_scan
try:
    from process_pdf import process_pdf
    PDF_SUPPORT = True
except ImportError:
    PDF_SUPPORT = False
import cv2
from PIL import Image, ImageTk


class AllergenProcessorUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Allergen Form Processor")
        self.root.geometry("900x700")
        
        self.input_path = None
        self.output_json = None
        self.warped_path = None
        self.is_pdf = False
        self.pdf_output_folder = None
        
        self.setup_ui()
    
    def setup_ui(self):
        # Main container
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Configure grid weights
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(0, weight=1)
        main_frame.rowconfigure(5, weight=1)
        
        # Title
        title_label = ttk.Label(main_frame, text="Allergen Form Processor", 
                               font=('Arial', 16, 'bold'))
        title_label.grid(row=0, column=0, columnspan=2, pady=(0, 10))
        
        # Input section
        input_frame = ttk.LabelFrame(main_frame, text="Input Image", padding="10")
        input_frame.grid(row=1, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=5)
        input_frame.columnconfigure(1, weight=1)
        
        self.input_label = ttk.Label(input_frame, text="No file selected", 
                                     foreground="gray")
        self.input_label.grid(row=0, column=0, sticky=tk.W, padx=(0, 10))
        
        ttk.Button(input_frame, text="Browse...", 
                  command=self.browse_input).grid(row=0, column=1, sticky=tk.E)
        
        # Parameters section
        params_frame = ttk.LabelFrame(main_frame, text="Processing Parameters", 
                                     padding="10")
        params_frame.grid(row=2, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=5)
        params_frame.columnconfigure(1, weight=1)
        
        # Page selection
        ttk.Label(params_frame, text="Page:").grid(row=0, column=0, sticky=tk.W, pady=2)
        self.page_var = tk.StringVar(value="auto")
        page_combo = ttk.Combobox(params_frame, textvariable=self.page_var, 
                                  values=["auto", "1", "2"], state="readonly", width=15)
        page_combo.grid(row=0, column=1, sticky=tk.W, pady=2, padx=(10, 0))
        
        # Orientation
        ttk.Label(params_frame, text="Orientation:").grid(row=1, column=0, sticky=tk.W, pady=2)
        self.orientation_var = tk.StringVar(value="auto")
        orientation_combo = ttk.Combobox(params_frame, textvariable=self.orientation_var,
                                        values=["auto", "normal", "upside-down"], 
                                        state="readonly", width=15)
        orientation_combo.grid(row=1, column=1, sticky=tk.W, pady=2, padx=(10, 0))
        
        # Debug mode
        self.debug_var = tk.BooleanVar(value=False)
        ttk.Checkbutton(params_frame, text="Save debug images", 
                       variable=self.debug_var).grid(row=2, column=0, columnspan=2, 
                                                     sticky=tk.W, pady=2)
        
        # Save warped image
        self.save_warped_var = tk.BooleanVar(value=False)
        ttk.Checkbutton(params_frame, text="Save warped image", 
                       variable=self.save_warped_var).grid(row=3, column=0, columnspan=2, 
                                                           sticky=tk.W, pady=2)
        
        # No-snap mode (disable row snapping)
        self.no_snap_var = tk.BooleanVar(value=False)
        ttk.Checkbutton(params_frame, text="Disable row snapping (no_snap)", 
                       variable=self.no_snap_var).grid(row=4, column=0, columnspan=2, 
                                                       sticky=tk.W, pady=2)
        
        # Output section
        output_frame = ttk.LabelFrame(main_frame, text="Output Options", padding="10")
        output_frame.grid(row=3, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=5)
        output_frame.columnconfigure(1, weight=1)
        
        self.save_json_var = tk.BooleanVar(value=False)
        ttk.Checkbutton(output_frame, text="Save JSON to file", 
                       variable=self.save_json_var,
                       command=self.toggle_json_save).grid(row=0, column=0, sticky=tk.W)
        
        self.json_path_label = ttk.Label(output_frame, text="", foreground="gray")
        self.json_path_label.grid(row=1, column=0, sticky=tk.W, padx=(20, 0))
        
        self.json_browse_btn = ttk.Button(output_frame, text="Choose location...",
                                          command=self.browse_json_output, state="disabled")
        self.json_browse_btn.grid(row=1, column=1, sticky=tk.E)
        
        # Process button
        button_frame = ttk.Frame(main_frame)
        button_frame.grid(row=4, column=0, columnspan=2, pady=10)
        
        self.process_btn = ttk.Button(button_frame, text="Process Image", 
                                      command=self.process_image,
                                      state="disabled")
        self.process_btn.pack(side=tk.LEFT, padx=5)
        
        ttk.Button(button_frame, text="Clear", 
                  command=self.clear_all).pack(side=tk.LEFT, padx=5)
        
        # Results section
        results_frame = ttk.LabelFrame(main_frame, text="Results", padding="10")
        results_frame.grid(row=5, column=0, columnspan=2, sticky=(tk.W, tk.E, tk.N, tk.S), 
                          pady=5)
        results_frame.columnconfigure(0, weight=1)
        results_frame.rowconfigure(0, weight=1)
        
        self.results_text = scrolledtext.ScrolledText(results_frame, height=15, 
                                                      wrap=tk.WORD, state="disabled")
        self.results_text.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Status bar
        self.status_var = tk.StringVar(value="Ready")
        status_bar = ttk.Label(main_frame, textvariable=self.status_var, 
                              relief=tk.SUNKEN, anchor=tk.W)
        status_bar.grid(row=6, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(5, 0))
    
    def browse_input(self):
        filetypes = [
            ("Image files", "*.png *.jpg *.jpeg *.PNG *.JPG *.JPEG"),
        ]
        if PDF_SUPPORT:
            filetypes.insert(0, ("PDF files", "*.pdf *.PDF"))
            filetypes.insert(0, ("All supported", "*.png *.jpg *.jpeg *.pdf *.PNG *.JPG *.JPEG *.PDF"))
        filetypes.append(("All files", "*.*"))
        
        filename = filedialog.askopenfilename(
            title="Select Allergen Form Image or PDF",
            filetypes=filetypes
        )
        if filename:
            self.input_path = filename
            self.is_pdf = filename.lower().endswith('.pdf')
            
            display_name = os.path.basename(filename)
            if self.is_pdf:
                display_name += " (PDF)"
            
            self.input_label.config(text=display_name, foreground="black")
            self.process_btn.config(state="normal")
            
            # Update button text based on file type
            if self.is_pdf:
                self.process_btn.config(text="Process PDF")
                self.status_var.set(f"Loaded PDF: {filename}")
            else:
                self.process_btn.config(text="Process Image")
                self.status_var.set(f"Loaded: {filename}")
    
    def toggle_json_save(self):
        if self.save_json_var.get():
            self.json_browse_btn.config(state="normal")
        else:
            self.json_browse_btn.config(state="disabled")
            self.output_json = None
            self.json_path_label.config(text="")
    
    def browse_json_output(self):
        filename = filedialog.asksaveasfilename(
            title="Save JSON Output",
            defaultextension=".json",
            filetypes=[("JSON files", "*.json"), ("All files", "*.*")]
        )
        if filename:
            self.output_json = filename
            self.json_path_label.config(text=os.path.basename(filename))
    
    def clear_all(self):
        self.input_path = None
        self.output_json = None
        self.warped_path = None
        self.is_pdf = False
        self.pdf_output_folder = None
        self.input_label.config(text="No file selected", foreground="gray")
        self.json_path_label.config(text="")
        self.results_text.config(state="normal")
        self.results_text.delete(1.0, tk.END)
        self.results_text.config(state="disabled")
        self.process_btn.config(state="disabled")
        self.process_btn.config(text="Process Image")
        self.status_var.set("Ready")
        self.page_var.set("auto")
        self.orientation_var.set("auto")
        self.debug_var.set(False)
        self.save_warped_var.set(False)
        self.no_snap_var.set(False)
        self.save_json_var.set(False)
        self.toggle_json_save()
    
    def update_results(self, text):
        self.results_text.config(state="normal")
        self.results_text.delete(1.0, tk.END)
        self.results_text.insert(1.0, text)
        self.results_text.config(state="disabled")
    
    def process_image(self):
        if not self.input_path:
            messagebox.showerror("Error", "Please select an input file first")
            return
        
        # Disable button during processing
        self.process_btn.config(state="disabled")
        
        if self.is_pdf:
            self.status_var.set("Processing PDF (this may take a while)...")
            # Run PDF processing in separate thread
            thread = threading.Thread(target=self.run_pdf_processing)
        else:
            self.status_var.set("Processing image...")
            # Run image processing in separate thread
            thread = threading.Thread(target=self.run_processing)
        
        thread.daemon = True
        thread.start()
    
    def run_processing(self):
        try:
            # Parse parameters
            page_number = None
            if self.page_var.get() != "auto":
                page_number = int(self.page_var.get())
            
            force_upside_down = False
            if self.orientation_var.get() == "upside-down":
                force_upside_down = True
                if page_number is None:
                    self.root.after(0, lambda: messagebox.showwarning(
                        "Warning", 
                        "Orientation can only be forced when page is manually selected. Using auto-detection."))
                    force_upside_down = False
            
            debug = self.debug_var.get()
            no_snap = self.no_snap_var.get()
            
            save_warped = None
            if self.save_warped_var.get():
                base_name = os.path.splitext(os.path.basename(self.input_path))[0]
                save_warped = f"{base_name}_warped.png"
            
            output_json = self.output_json if self.save_json_var.get() else None
            
            # Run processing
            json_result = process_scan(
                self.input_path,
                output_json=output_json,
                debug=debug,
                page_number=page_number,
                force_upside_down=force_upside_down,
                save_warped=save_warped,
                no_snap=no_snap
            )
            
            # Parse results
            result_data = json.loads(json_result)
            
            # Format results for display
            results_text = "=" * 60 + "\n"
            results_text += "PROCESSING COMPLETE\n"
            results_text += "=" * 60 + "\n\n"
            results_text += f"Input: {os.path.basename(self.input_path)}\n"
            results_text += f"Page: {result_data['page']}\n"
            results_text += f"Total marked allergens: {result_data['total_marked']}\n\n"
            
            if result_data['total_marked'] > 0:
                results_text += "Marked Allergens:\n"
                results_text += "-" * 60 + "\n"
                for i, allergen in enumerate(result_data['marked_allergens'], 1):
                    results_text += f"{i}. {allergen}\n"
            else:
                results_text += "No allergens detected.\n"
            
            # Display text detections if any were found
            if 'text_detections' in result_data and result_data['text_detections']:
                results_text += "\n" + "=" * 60 + "\n"
                results_text += "Detected Text Fields:\n"
                results_text += "=" * 60 + "\n"
                
                # Iterate through all text columns
                for col_idx, col_data in result_data['text_detections'].items():
                    results_text += f"\nColumn {col_idx}:\n"
                    results_text += "-" * 40 + "\n"
                    
                    if col_data['rows']:
                        for row_data in col_data['rows']:
                            results_text += f"Row {row_data['row']}: {row_data['text']}\n"
                    else:
                        results_text += "No text detected.\n"
            
            results_text += "\n" + "=" * 60 + "\n"
            results_text += "JSON Output:\n"
            results_text += "=" * 60 + "\n"
            results_text += json.dumps(result_data, indent=2, ensure_ascii=False)
            
            # Update UI in main thread
            self.root.after(0, lambda: self.update_results(results_text))
            
            status_msg = f"✓ Processed successfully. Found {result_data['total_marked']} allergens."
            self.root.after(0, lambda: self.status_var.set(status_msg))
            
        except Exception as e:
            error_msg = f"Error during processing:\n{str(e)}"
            self.root.after(0, lambda: self.update_results(error_msg))
            self.root.after(0, lambda: messagebox.showerror("Processing Error", str(e)))
            self.root.after(0, lambda: self.status_var.set(f"Error: {str(e)}"))
        
        finally:
            # Re-enable button
            self.root.after(0, lambda: self.process_btn.config(state="normal"))
    
    def run_pdf_processing(self):
        """Process PDF file in background thread."""
        try:
            # Parse parameters
            page_number = None
            if self.page_var.get() != "auto":
                page_number = int(self.page_var.get())
            
            debug = self.debug_var.get()
            no_snap = self.no_snap_var.get()
            
            # Generate output folder name
            pdf_basename = os.path.splitext(os.path.basename(self.input_path))[0]
            pdf_dir = os.path.dirname(self.input_path)
            from datetime import datetime
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            output_folder = os.path.join(pdf_dir, f"output_{pdf_basename}_{timestamp}")
            
            self.pdf_output_folder = output_folder
            
            # Run PDF processing
            result_data = process_pdf(
                self.input_path,
                output_folder=output_folder,
                debug=debug,
                dpi=200,
                page_number=page_number,
                no_snap=no_snap
            )
            
            # Format results for display
            results_text = "=" * 60 + "\n"
            results_text += "PDF PROCESSING COMPLETE\n"
            results_text += "=" * 60 + "\n\n"
            results_text += f"Input: {os.path.basename(self.input_path)}\n"
            results_text += f"Total pages: {result_data['total_pages']}\n"
            results_text += f"Total allergens found: {result_data['total_marked_allergens']}\n"
            results_text += f"Output folder: {output_folder}\n\n"
            
            # Show results per page
            for page in result_data['pages']:
                results_text += "-" * 60 + "\n"
                results_text += f"Page {page['page_number']}:\n"
                
                if 'error' in page:
                    results_text += f"  Error: {page['error']}\n"
                else:
                    results_text += f"  Form page: {page.get('page', 'N/A')}\n"
                    results_text += f"  Allergens found: {page.get('total_marked', 0)}\n"
                    
                    if page.get('marked_allergens'):
                        for allergen in page['marked_allergens']:
                            results_text += f"    • {allergen}\n"
            
            # Summary of all allergens
            if result_data['all_allergens']:
                results_text += "\n" + "=" * 60 + "\n"
                results_text += "ALL DETECTED ALLERGENS:\n"
                results_text += "=" * 60 + "\n"
                for i, allergen in enumerate(result_data['all_allergens'], 1):
                    results_text += f"{i}. {allergen}\n"
            
            results_text += "\n" + "=" * 60 + "\n"
            results_text += f"Results saved to: {output_folder}/results.json\n"
            results_text += "=" * 60 + "\n"
            
            # Update UI in main thread
            self.root.after(0, lambda: self.update_results(results_text))
            
            status_msg = f"✓ PDF processed. {result_data['total_pages']} pages, {result_data['total_marked_allergens']} allergens."
            self.root.after(0, lambda: self.status_var.set(status_msg))
            
            # Offer to open output folder
            self.root.after(0, lambda: self.offer_open_folder(output_folder))
            
        except Exception as e:
            import traceback
            error_msg = f"Error during PDF processing:\n{str(e)}\n\n{traceback.format_exc()}"
            self.root.after(0, lambda: self.update_results(error_msg))
            self.root.after(0, lambda: messagebox.showerror("Processing Error", str(e)))
            self.root.after(0, lambda: self.status_var.set(f"Error: {str(e)}"))
        
        finally:
            # Re-enable button
            self.root.after(0, lambda: self.process_btn.config(state="normal"))
    
    def offer_open_folder(self, folder_path):
        """Ask user if they want to open the output folder."""
        if messagebox.askyesno("Processing Complete", 
                               f"PDF processing complete!\n\nOutput saved to:\n{folder_path}\n\nOpen output folder?"):
            import subprocess
            import sys
            if sys.platform == 'darwin':  # macOS
                subprocess.run(['open', folder_path])
            elif sys.platform == 'win32':  # Windows
                subprocess.run(['explorer', folder_path])
            else:  # Linux
                subprocess.run(['xdg-open', folder_path])


def main():
    root = tk.Tk()
    app = AllergenProcessorUI(root)
    root.mainloop()


if __name__ == "__main__":
    main()