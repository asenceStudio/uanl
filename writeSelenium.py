import unittest
from selenium import webdriver
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service

# Heredamos la clase de unitest.TestCase

class PythonOrgSearch(unittest.TestCase):

    def setUp(self):
        # Usamos el chromdriver correcto
        service = Service("./chromedriver.exe")
        options = webdriver.ChromeOptions()
        options.add_argument("--start-maximized")
        # ---------------------------------
        # Creamos la instancia de google
        self.driver = webdriver.Chrome(service=service, options=options)

    def test_search_in_python_org(self):
        # Referencia local del metodo setup
        driver = self.driver
        driver.get("http://www.python.org")
        self.assertIn("Python", driver.title)
        elem = driver.find_element(By.NAME, "q")
        elem.send_keys("pycon")
        elem.send_keys(Keys.RETURN)
        self.assertNotIn("No results found.", driver.page_source)


    def tearDown(self):
        self.driver.close()

if __name__ == "__main__":
    unittest.main()