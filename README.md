# Local AI Assistant Mobile Version
Responsive Flask interface for a local GGUF text model. I used my original desktop assistant's personality prompts and llama_cpp chat completion approach. Separate browser-memory conversations for Atlas, Jester and Reaper. There isn't any vision or voice in this version.

## Windows setup
Use the Python 3.12 environment where llama-cpp-python already works. Install Flask with `py -3.12 -m pip install flask`. Run `py -3.12 mobile_app.py "C:\path\to\text-model.gguf"`. Use a regular text model, not mmproj. CPU is default; GPU offload requires a compatible llama_cpp build.

Open http://127.0.0.1:5000 on PC. On a phone on the same trusted Wi-Fi, open http://PC-IP:5000 (find IPv4 using ipconfig). Enter the access code printed in the terminal. Allow firewall access on private networks only if needed. Do not expose this development server to the internet; HTTP is unencrypted. 
