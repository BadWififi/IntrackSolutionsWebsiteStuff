#!/usr/bin/env python3
import http.server
import socketserver
from http.server import SimpleHTTPRequestHandler
import os

class CORSRequestHandler(SimpleHTTPRequestHandler):
    def end_headers(self):
        # Allow all origins
        self.send_header('Access-Control-Allow-Origin', '*')
        # Allow common HTTP methods
        self.send_header('Access-Control-Allow-Methods', 'GET, POST, PUT, DELETE, OPTIONS')
        # Allow common headers
        self.send_header('Access-Control-Allow-Headers', 'Content-Type, Authorization, X-Requested-With')
        # Cache CORS preflight for 1 hour
        self.send_header('Access-Control-Max-Age', '3600')
        super().end_headers()
    
    def do_OPTIONS(self):
        # Handle preflight requests
        self.send_response(200)
        self.end_headers()

if __name__ == "__main__":
    PORT = 8000
    DIRECTORY = "C:\Users\amcra\website-and-file-hosting\ServerCode"  # Current directory, change as needed
    
    # Change to the directory you want to serve
    os.chdir("C:\Users\amcra\website-and-file-hosting\GlbFiles\GLB")
    
    with socketserver.TCPServer(("", PORT), CORSRequestHandler) as httpd:
        print(f"CORS-enabled server serving at http://localhost:{PORT}/")
        print(f"Serving directory: {os.getcwd()}")
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print("\nServer stopped.")