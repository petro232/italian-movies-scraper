import subprocess
import asyncio
import sys 
import os 

python_excutable=sys.executable      # for activating the VM 

script_dir=os.path.dirname(os.path.abspath(__file__))
main_script=os.path.join(script_dir,"main.py")
test_script=os.path.join(script_dir,"test_json.py")


subprocess.run([python_excutable,main_script])
subprocess.run([python_excutable,test_script])




