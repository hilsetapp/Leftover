import subprocess,sys,json,urllib.request,urllib.error,os
from playwright.sync_api import sync_playwright
p=subprocess.Popen([sys.executable,"-m","leftover","--demo","--no-browser"],stdout=subprocess.PIPE,text=True)
try:
 url=p.stdout.readline().strip(); root=url.split("#")[0]; token=url.split("#")[1]
 try: urllib.request.urlopen(root+"api/state"); raise AssertionError("unauthenticated")
 except urllib.error.HTTPError as e: assert e.code==403
 with urllib.request.urlopen(urllib.request.Request(root+"api/state",headers={"X-Leftover-Token":token})) as r: assert len(json.load(r)["rows"])==22
 with sync_playwright() as pw:
  browser=pw.chromium.launch(headless=True)
  page=browser.new_page(viewport={"width":1440,"height":940},device_scale_factor=1)
  errors=[];page.on("pageerror",lambda e: errors.append(str(e)))
  page.goto(url);page.locator("#projectCount").wait_for();page.wait_for_function("document.getElementById('projectCount').textContent==='3'")
  page.screenshot(path="assets/dashboard.png",full_page=True)
  page.get_by_role("button",name="AI Assistant",exact=False).click()
  assert page.locator("#detail tbody tr").count()==12
  page.screenshot(path="assets/processes.png",full_page=True)
  page.locator("#lang").select_option("ru");assert page.locator("h1").inner_text()=="Что ещё работает?"
  page.locator("#suspects").click();assert page.locator("#projects tr").count()==3
  page.locator("#lang").select_option("es");assert page.locator("h1").inner_text()=="¿Qué sigue ejecutándose?"
  page.locator("#lang").select_option("de");assert page.locator("h1").inner_text()=="Was läuft noch?"
  assert not errors,errors
  browser.close()
 print("HTTP authorization and browser UI tests passed")
finally: p.terminate();p.wait(timeout=5)
