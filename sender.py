# Coleen Quirim
# 20805907
# CS 145 LAB1

import sys
import socket
import hashlib
import argparse

def compute_checksum(packet):
    return hashlib.md5(packet.encode('utf-8')).hexdigest()

def get_payload(payload_filename):
    # read payload file
    payload_file = open(payload_filename, "r")
    payload_string = payload_file.read()
    return payload_string

def send_payload(transaction_int, udp_clientSock, f_filename, a_IP, s_port_receiver, c_port_sender, i_ID):
    payload_string = get_payload(f_filename)
    seq_int = 0
    transaction_number = str(int(transaction_int)).zfill(7)
    sent_packet_count = 0

    payload_chunk_size = int(0.05 * len(payload_string))
    print("chunk size is {0}, string length is {1}\n".format(payload_chunk_size, len(payload_string)))
    start = 0
    z = 0
    end = start + payload_chunk_size

    while (end < len(payload_string)):
        sequence_number = str(seq_int).zfill(7)
        payload_chunk = payload_string[start : end]
        if (end == len(payload_string)):
            z = 1

        packet_string = "ID{0}SN{1}TXN{2}LAST{3}{4}".format(i_ID, sequence_number, transaction_number, z, payload_chunk)
        print("{0}\n".format(packet_string))
        udp_clientSock.sendto(packet_string.encode(), (a_IP, int(s_port_receiver)))

        # receive ACK message
        data, addr = udp_clientSock.recvfrom(1024)
        if len(data) > 0:
            try:
                data_string = data.decode()
            except socket.error():
                payload_chunk_size = int(0.9 * payload_chunk_size)
                print("adjusting chunk size to {0}\n".format(payload_chunk_size))
            else: 
                print(data_string)

            if (data_string[0:3] == 'ACK'):
                payload_chunk_size += int(0.0025 * len(payload_string))
                start = start + payload_chunk_size
                end = start + payload_chunk_size
                seq_int += 1

def parse_cmd(input_str):
    args = argparse.ArgumentParser()
    args.add_argument('-f', dest='f', default = "8e1292ed.txt")
    args.add_argument('-a', dest='a', default = "10.0.7.141")
    args.add_argument('-s', dest='s', default = 9000, type=int)
    args.add_argument('-c', dest='c', default = 6736, type=int)
    args.add_argument('-i', dest='i', default = "8e1292ed")

    cmd_args = args.parse_args()
    print(cmd_args)

    return cmd_args

def main():
    # FOR PARSING ARGUMENTS
    # args_list is a list of arguments starting from after sys.argv[0]
    # which is the filename "sender.py"
    args_list = sys.argv[1:]

    # parse arguments and set them to the following variables for later use
    cmd_args = parse_cmd(args_list)

    f_filename = str(cmd_args.f)
    a_IP = str(cmd_args.a)
    s_port_receiver = int(cmd_args.s)
    c_port_sender = int(cmd_args.c)
    i_ID = str(cmd_args.i)

    # print arguments for verification
    print("-f: {0} | -a: {1} | -s: {2} | -c: {3} | -i: {4}".format(f_filename, a_IP, s_port_receiver, c_port_sender, i_ID))
        
    ### FOR SENDING INTENT MESSAGE
    # intent message format
    INTENT_MESSAGE = "ID{0}".format(i_ID)

    # connection via udp
    udp_clientSock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    udp_clientSock.bind((socket.gethostbyname(socket.gethostname()), c_port_sender))

    # send Intent Message via udp
    udp_clientSock.sendto(INTENT_MESSAGE.encode(), (a_IP, int(s_port_receiver)))

    print("Waiting to receive Accept Message\n")
    # receive Accept Message from server via udp
    data = udp_clientSock.recv(1024)
    if len(data) > 0:
        print("TRANSACTION NUMBER IS: {0}\n".format(data.decode()))
        print("data is {0}".format(data))
        send_payload(data, udp_clientSock, f_filename, a_IP, s_port_receiver, c_port_sender, i_ID)

if __name__ == "__main__":
    main()
