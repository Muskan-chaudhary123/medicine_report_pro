import logging
import os
import sqlite3
from flask_sqlalchemy import SQLAlchemy

def get_logger():
    logger = logging.getLogger("root")
    logger.setLevel(logging.INFO)
    formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
    file_handler = logging.FileHandler('app.log')
    file_handler.setFormatter(formatter)
    logger.addHandler(file_handler)
    return logger

db = SQLAlchemy()
basedir = os.path.abspath(os.path.dirname(__file__))

def configure_sqlalchemy(app):
    app.config['SQLALCHEMY_DATABASE_URI'] = f'sqlite:///{os.path.join(basedir, "invoice_data_new.db")}'
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    app.config['SQLALCHEMY_ECHO'] = False
    db.init_app(app)


def get_db_connection():
    conn = sqlite3.connect('invoice_data.db')
    conn.row_factory = sqlite3.Row
    return conn
