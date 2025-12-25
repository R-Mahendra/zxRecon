import random
from colorama import init, Fore

init(autoreset=True)


def zxHeader():
    header1 = """

   ▄███████▄     ▄█    █▄       ▄████████    ▄████████ ███▄▄▄▄   ▀████    ▐████▀ 
  ██▀     ▄██   ███    ███     ███    ███   ███    ███ ███▀▀▀██▄   ███▌   ████▀  
        ▄███▀   ███    ███     ███    ███   ███    █▀  ███   ███    ███  ▐███    
   ▀█▀▄███▀▄▄  ▄███▄▄▄▄███▄▄   ███    ███  ▄███▄▄▄     ███   ███    ▀███▄███▀    
    ▄███▀   ▀ ▀▀███▀▀▀▀███▀  ▀███████████ ▀▀███▀▀▀     ███   ███    ████▀██▄     
  ▄███▀         ███    ███     ███    ███   ███    █▄  ███   ███   ▐███  ▀███    
  ███▄     ▄█   ███    ███     ███    ███   ███    ███ ███   ███  ▄███     ███▄  
   ▀████████▀   ███    █▀      ███    █▀    ██████████  ▀█   █▀  ████       ███▄ 
    """

    header2 = """

  ███████╗██╗  ██╗ █████╗ ███████╗███╗   ██╗██╗  ██╗
  ╚══███╔╝██║  ██║██╔══██╗██╔════╝████╗  ██║╚██╗██╔╝
    ███╔╝ ███████║███████║█████╗  ██╔██╗ ██║ ╚███╔╝ 
   ███╔╝  ██╔══██║██╔══██║██╔══╝  ██║╚██╗██║ ██╔██╗ 
  ███████╗██║  ██║██║  ██║███████╗██║ ╚████║██╔╝ ██╗
  ╚══════╝╚═╝  ╚═╝╚═╝  ╚═╝╚══════╝╚═╝  ╚═══╝╚═╝  ╚═╝                                             
    """

    head = [ header1, header2]
    banner_Acak = random.choice(head)

    daftar_warna = [
        Fore.RED,
        Fore.GREEN,
        Fore.YELLOW,
        Fore.BLUE,
        Fore.MAGENTA,
        Fore.CYAN,
        Fore.WHITE,
        Fore.LIGHTRED_EX,
        Fore.LIGHTGREEN_EX,
        Fore.LIGHTYELLOW_EX,
        Fore.LIGHTBLUE_EX,
        Fore.LIGHTMAGENTA_EX,
        Fore.LIGHTCYAN_EX,
        Fore.LIGHTWHITE_EX,
    ]

    Warna_Random = random.choice(daftar_warna)

    print(Warna_Random + banner_Acak)