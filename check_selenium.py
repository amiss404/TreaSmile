import pkg_resources

try:
    selenium_version = pkg_resources.get_distribution('selenium').version
    print(f"Selenium已安装: 版本 {selenium_version}")
except pkg_resources.DistributionNotFound:
    print("Selenium未安装")
    
try:
    from selenium import webdriver
    print("Selenium模块可导入")
except ImportError as e:
    print(f"无法导入Selenium: {e}")
