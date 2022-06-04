# Coleen Quirim
# 201805907
# CS 145 LAB1

# libraries imported
import sys
import socket
import hashlib
import argparse
import math
import time

# given function for computing checksum 
def compute_checksum(packet):
    return hashlib.md5(packet.encode('utf-8')).hexdigest()

# function for getting content of given payload file
def get_payload(payload_filename):
    # open and read payload file
    payload_file = open(payload_filename, "r")
    payload_string = payload_file.read()

    # returning payload file contents
    return payload_string

def find_max_size(payload_string, transaction_int, udp_clientSock, a_IP, s_port_receiver, i_ID, start_time):
    udp_clientSock.settimeout(5)

    payload_size = len(payload_string)
    transaction_number = str(int(transaction_int)).zfill(7)
    sequence_number = str(0).zfill(7)
    z = 0

    payload_size_guesses = {}

    initial_ratio = 0.125
    ratio_slice = 0.85
    payload_chunk_size = math.floor(initial_ratio * payload_size)
    
    while (True):
        print("TRY Chunk size: {0} | String length: {1}".format(payload_chunk_size, payload_size))
        
        payload_chunk = payload_string[0:payload_chunk_size]
        packet_string = "ID{0}SN{1}TXN{2}LAST{3}{4}".format(i_ID, sequence_number, transaction_number, z, payload_chunk)
        payload_size_guesses[compute_checksum(packet_string)] = payload_chunk_size

        print("Trying to send: {0}\n".format(packet_string))
        
        udp_clientSock.sendto(packet_string.encode(), (a_IP, int(s_port_receiver)))


        try:
            ACK, addr = udp_clientSock.recvfrom(1024)
        except socket.error:
            payload_chunk_size = math.floor(ratio_slice * payload_chunk_size)
        else:
            ACK_msg = ACK.decode()
            print("Server sends: {0}".format(ACK_msg))
            #if (ACK_msg[-32:] == compute_checksum(packet_string)):
            final_size = payload_size_guesses.get(ACK_msg[-32:])
            print("Equal checksum found. Sending {0} characters each round.\n".format(final_size))
            print("Succesfully sent ({0}/{1}) characters.".format(final_size, payload_size))
            break

    end_time = time.time()
    print("Time to find max payload size: {0}\n".format(round(end_time - start_time), 3))
    return final_size

def send_payload(transaction_int, udp_clientSock, f_filename, a_IP, s_port_receiver, c_port_sender, i_ID, payload_string, size):
    
    udp_clientSock.settimeout(10)
    
    seq_int = 1
    transaction_number = str(int(transaction_int)).zfill(7)
    z = 0
    characters_sent = size

    # start of next packet sent is at index size
    start = size
    end = start + size

    while (True):
        sequence_number = str(seq_int).zfill(7)

        if (end >= len(payload_string)):
            z = 1
            payload_chunk = payload_string[start : ]
        else:
            payload_chunk = payload_string[start : end]

        packet_string = "ID{0}SN{1}TXN{2}LAST{3}{4}".format(i_ID, sequence_number, transaction_number, z, payload_chunk)
        print("Sending packet\t{0}".format(packet_string))
        udp_clientSock.sendto(packet_string.encode(), (a_IP, int(s_port_receiver)))

        try:
            ACK, addr = udp_clientSock.recvfrom(1024)
            ACK_msg = ACK.decode()
        except socket.error:
            break

        if (ACK_msg[-32:] == compute_checksum(packet_string)):
            characters_sent = characters_sent + size
            
            if (end > len(payload_string)):
                print("Succesfully sent ({0}/{1}) characters.".format(len(payload_string), len(payload_string)))
                break

            print("Succesfully sent ({0}/{1}) characters.".format(characters_sent, len(payload_string)))

            start = start + size
            end = end + size
            seq_int += 1

# function for parsing arguments in command input
# documentation for argparse can be found in https://docs.python.org/3/howto/argparse.html
def parse_cmd(input_str):
    args = argparse.ArgumentParser()

    # adding arguments to args and setting default values
    args.add_argument('-f', dest='f', default = "8e1292ed.txt")
    args.add_argument('-a', dest='a', default = "10.0.7.141")
    args.add_argument('-s', dest='s', default = 9000, type=int)
    args.add_argument('-c', dest='c', default = 6737, type=int)
    args.add_argument('-i', dest='i', default = "8e1292ed")

    cmd_args = args.parse_args()

    # returning parsed arguments
    return cmd_args

def main():
    ### FOR PARSING ARGUMENTS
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

    # connection via udp, set a timeout, and bind with sender port
    udp_clientSock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    udp_clientSock.settimeout(10)
    udp_clientSock.bind((socket.gethostbyname(socket.gethostname()), c_port_sender))

    # send Intent Message via udp
    udp_clientSock.sendto(INTENT_MESSAGE.encode(), (a_IP, int(s_port_receiver)))

    print("Waiting to receive Accept Message...\n")
    # receive Accept Message from server via udp
    data = udp_clientSock.recv(1024)
    if len(data) > 0:
        print("TRANSACTION NUMBER IS: {0}\n".format(data.decode()))
        payload_string = get_payload(f_filename)

        start_time = time.time()
        print("-------- FINDING MAX PACKET SIZE --------")
        size = find_max_size(payload_string, int(data), udp_clientSock, a_IP, s_port_receiver, i_ID, start_time)

        print("-------- SENDING OTHER PACKETS --------")
        send_payload(int(data), udp_clientSock, f_filename, a_IP, s_port_receiver, c_port_sender, i_ID, payload_string, size)

        print("-------- END OF TRANSACTION --------")
        end_time = time.time()
        print("Time to send payload: {0}\n".format(round(end_time - start_time), 3))

if __name__ == "__main__":
    main()
