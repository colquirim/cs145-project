# Coleen Quirim
# 20805907
# CS 145 LAB1

import sys
import socket
import hashlib

# default values of flags
f_filename = "8e1292ed.txt"
a_IP = "10.0.7.141"
s_port_receiver = 9000
c_port_sender = 6737
i_ID = "8e1292ed"

def compute_checksum(packet):
    return hashlib.md5(packet.encode('utf-8')).hexdigest()

def get_payload(payload_filename):
    # read payload file
    payload_file = open(payload_filename, "r")
    payload_string = payload_file.read()
    return payload_string

def divide_payload(payload_string, payload_chunk_size):
    payload_length = len(payload_string)
    #payload_chunk_size = 4

    # divide payload into character chunks of payload_chunk_size
    payload_chunks = [payload_string[i : i + payload_chunk_size] for i in range(0, payload_length, payload_chunk_size)]

    return payload_chunks

def send_payload(transaction_int, udp_clientSock):
    payload_string = get_payload(f_filename)
    seq_int = 0
    transaction_number = str(int(transaction_int)).zfill(7)
    sent_packet_count = 0

    payload_chunk_size = int(0.1 * len(payload_string))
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
                payload_chunk_size += int(0.025 * len(payload_string))
                start = start + payload_chunk_size
                end = start + payload_chunk_size
                seq_int += 1
        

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
        if flag in args:
            ind = args.index(flag) + 1
            arg_parsed.append(args[ind])
        else:
            if (flag == '-f'): arg_parsed.append(f_filename)
            elif (flag == '-a'): arg_parsed.append(a_IP)
            elif (flag == '-s'): arg_parsed.append(s_port_receiver)
            elif (flag == '-c'): arg_parsed.append(c_port_sender)
            elif (flag == '-i'): arg_parsed.append(i_ID)
    
    #print(arg_parsed)
    return arg_parsed[0], arg_parsed[1], int(arg_parsed[2]), int(arg_parsed[3]), arg_parsed[4]

def main():
    # args is list of arguments starting from after sys.argv[0]
    # which is the filename "sender.py"
    args = sys.argv[1:]

    # first check if command typed in has complete arguments
    # valid_cmd = '-f' in args and '-a' in args and '-s' in args and '-c' in args and '-i' in args

    # the list args must have 10 elements
    # (five flags and their respective values) 
    #if (len(args) == 10 and valid_cmd):

    # any flag is indicated
        # get the parsed values of the arguments
    #parse_cmd(args)
    f_filename, a_IP, s_port_receiver, c_port_sender, i_ID = parse_cmd(args)
        #print(f_filename, a_IP, s_port_receiver, c_port_sender, i_ID)
        
    INTENT_MESSAGE = "ID{0}".format(i_ID)

    # connection via udp
    udp_clientSock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    udp_clientSock.bind((socket.gethostbyname(socket.gethostname()), c_port_sender))

    # send Intent Message via udp
    udp_clientSock.sendto(INTENT_MESSAGE.encode(), (a_IP, int(s_port_receiver)))

    print("Waiting to receive Accept Message\n")
    # receive Accept Message from server via udp
    data, addr = udp_clientSock.recvfrom(1024)
    if len(data) > 0:
        print(data.decode())
        send_payload(data, udp_clientSock)

if __name__ == "__main__":
    main()
