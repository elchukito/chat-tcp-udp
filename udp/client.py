# feito por: Rafael da Silva e Nycollas Soares Ferreira C.

import socket
import random
import os

def clear_screen():
    os.system('cls' if os.name == 'nt' else 'clear')

def get_user_name():
    clear_screen()
    print('(1) Regular user')
    print('(2) Anonymous')
    op = input('Escolha: ')
 
    if op == '2':
        return f'anonymous{random.randint(1000, 9999)}'

    return input('type your name: ')

def connect_server(host: str, port: int):
    client_socket =  socket.socket(socket.AF_INET, socket.SOCK_DGRAM)

    name = get_user_name()
    client_socket.sendto(f'{name}!#/JOIN'.encode('utf-8'), (host,port))
    clear_screen()

    print('("/exit" to exit server)')
    while True:
        message = input('\ntype you message: ')
        if message == '/exit':
            break

        data = f"{name}!#{message}".encode('utf-8')

        client_socket.sendto(data, (host,port))

    client_socket.sendto(f'{name}!#/EXIT'.encode('utf-8'), (host,port))

if __name__=='__main__':

    # HOST = 'ip do servidor'
    HOST = 'localhost'
    PORT = 8000

    connect_server(HOST,PORT)
