# Coleen Quirim
# 20805907
# CS 145 LAB1

import sys
import socket

UDP_LISTENING_PORT = 6737
INTENT_MESSAGE = "ID8e1292ed"

def parse_cmd(args):
    # list of flags and initialize empty list of argument values
    # index of parsed argument values should later on 
    # match that of the flag list
    flags_list = ['-f', '-a', '-s', '-c', '-i']
    arg_parsed = []

    # flags may come in any order in the command
    # find value of each flag in arguments list
    # unparsed value is in index after flag
    for flag in flags_list:
        ind = args.index(flag) + 1
        arg_parsed.append(args[ind])
    
    return arg_parsed[0], arg_parsed[1], int(arg_parsed[2]), int(arg_parsed[3]), arg_parsed[4]

def main():
    # args is list of arguments starting from after sys.argv[0]
    # which is the filename "sender.py"
    args = sys.argv[1:]

    # first check if command typed in has complete arguments
    valid_cmd = '-f' in args and '-a' in args and '-s' in args and '-c' in args and '-i' in args

    # the list args must have 10 elements
    # (five flags and their respective values) 
    if (len(args) == 10 and valid_cmd):

        # get the parsed values of the arguments
        f_filename, a_IP, s_port_receiver, c_port_sender, i_ID = parse_cmd(args)

        # connection via udp
        udp_clientSock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        udp_clientSock.bind((socket.gethostbyname(socket.gethostname()), c_port_sender))

        # send Intent Message via udp
        udp_clientSock.sendto(INTENT_MESSAGE.encode(), (a_IP, int(s_port_receiver)))
        print("Waiting to senddd\n")
        # receive Accept Message from server via udp
        data, addr = udp_clientSock.recvfrom(1024)
        print("Waiting to receive Accept Message\n")
        if len(data) > 0:
            print(data.decode())

if __name__ == "__main__":
    main()