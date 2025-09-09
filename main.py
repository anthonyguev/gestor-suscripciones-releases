#!/usr/bin/env python3
"""
Main Application Entry Point
"""
import sys
import logging
from pathlib import Path
from PyQt6.QtWidgets import QApplication
from PyQt6.QtCore import Qt, QTranslator, QLocale
from PyQt6.QtGui import QIcon, QFont

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent))

from config.settings import APP_NAME, WINDOW_WIDTH, WINDOW_HEIGHT, FONT_FAMILY, FONT_SIZE
from models.base import init_db
from views.main_window import MainWindow
from views.login_dialog import LoginDialog
from utils.logger import setup_logging

def main():
    """Main application entry point"""
    # Setup logging
    setup_logging()
    logger = logging.getLogger(__name__)
    
    try:
        # Initialize database
        logger.info("Initializing database...")
        init_db()
        
        # Create Qt Application
        app = QApplication(sys.argv)
        app.setApplicationName(APP_NAME)
        app.setOrganizationName("Subscription Manager Inc.")
        
        # Set application style
        app.setStyle('Fusion')
        
        # Set default font
        font = QFont(FONT_FAMILY, FONT_SIZE)
        app.setFont(font)
        
        # Show login dialog
        login = LoginDialog()
        if login.exec() == LoginDialog.DialogCode.Accepted:
            # Get logged user
            user = login.get_user()
            
            # Create and show main window
            window = MainWindow(user)
            window.resize(WINDOW_WIDTH, WINDOW_HEIGHT)
            window.show()
            
            # Start event loop
            sys.exit(app.exec())
        else:
            sys.exit(0)
            
    except Exception as e:
        logger.error(f"Application error: {e}", exc_info=True)
        sys.exit(1)

if __name__ == "__main__":
    main()
