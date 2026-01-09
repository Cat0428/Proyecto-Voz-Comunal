import unittest
from mongo import mongo_db

class TestMongoConnection(unittest.TestCase):
    def test_conexion(self):
        """Prueba que la conexión a MongoDB se realiza correctamente."""
        
        # mongo_db es una instancia válida de una base de datos
        self.assertIsNotNone(mongo_db)

        # Listar colecciones para validar la conexión
        colecciones = mongo_db.list_collection_names()
        self.assertIsInstance(colecciones, list)

if __name__ == "__main__":
    unittest.main()
