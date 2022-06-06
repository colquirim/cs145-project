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

# function for finding the maximum size of entire payload per packet
def find_max_size(payload_string, transaction_int, udp_clientSock, a_IP, s_port_receiver, i_ID, start_time):

    # setting timeout to 1 to just send possible payload chunk sizes
    udp_clientSock.settimeout(1)

    # getting payload size and 
    # setting transaction number, sequence number (0), and z (0) for first packet
    payload_size = len(payload_string)
    transaction_number = str(int(transaction_int)).zfill(7)
    sequence_number = str(0).zfill(7)
    z = 0

    # dictionary for guesses for payload chunk sizes
    # index key is computed checksum, value is size guess
    payload_size_guesses = {}

    # initial_ratio is 1/8 for first dividing the packet
    # ratio_slice is for dividing the packet after the first divide
    # payload_chunk_size is the initial guess of chunk size
    initial_ratio = 0.125
    ratio_slice = 0.85
    payload_chunk_size = math.floor(initial_ratio * payload_size)
    
    # while loop for finding the right size
    while (True):
        # for each round, starts with trying a chunk size
        # print statement for trying this round chunk size and total length of payload
        print("TRY Chunk size: {0} | String length: {1}".format(payload_chunk_size, payload_size))
        
        # payload_chunk is string to be sent in packet; length of payload_chunk, starting from index 0
        # packet_string is the total packet string to be sent to the server, with all the necessary details
        # we add this computed checksum along with the payload_chunk_size in the dictionary payload_size_guesses
        payload_chunk = payload_string[0 : payload_chunk_size]
        packet_string = "ID{0}SN{1}TXN{2}LAST{3}{4}".format(i_ID, sequence_number, transaction_number, z, payload_chunk)
        payload_size_guesses[compute_checksum(packet_string)] = payload_chunk_size

        # print statement for trying to send the whole packet_string
        print("Trying to send: {0}\n".format(packet_string))
        # sending packet_string to server 
        udp_clientSock.sendto(packet_string.encode(), (a_IP, int(s_port_receiver)))

        # try-except blocks for catching errors
        # in case we don't receive an ACK from server, 
        # we reduce the size of payload_chunk_size by slicing it with the ratio_slice
        try:
            ACK, addr = udp_clientSock.recvfrom(1024)
        except socket.error:
            # if statement for not reducing 1 further to 0
            if (payload_chunk_size != 1):
                payload_chunk_size = math.floor(ratio_slice * payload_chunk_size)
        else:
            # when we do receive a message from server, we decode and print it on the terminal
            ACK_msg = ACK.decode()
            print("Server sends: {0}".format(ACK_msg))

            # because this would be the first ACKed message we'd receive from the server, 
            # this tells us that one of the "guess" packets we sent got it right
            # we get the value for the maximum segment size by 
            # using the checksum from ACK_msg as a key in payload_size_guesses
            # to access the value for that successful guess
            # and break from the loop
            # at this point we have successfully sent the first packet
            final_size = payload_size_guesses.get(ACK_msg[-32 : ])
            print("Equal checksum found. Sending {0} characters each round.\n".format(final_size))
            print("Succesfully sent ({0}/{1}) characters.".format(final_size, payload_size))
            break

    # code block to check how long it took to find the maximum size
    end_time = time.time()
    print("Time to find max payload size: {0}\n".format(round(end_time - start_time), 3))

    # return final_size to be used later
    return final_size

# function for sending other packets // entire payload
def send_payload(transaction_int, udp_clientSock, f_filename, a_IP, s_port_receiver, c_port_sender, i_ID, payload_string, size):
   
    # setting the socket timeout to 5
    udp_clientSock.settimeout(5)
    
    # seq_int is 1 because we sent the sequence number 0 earlier
    # transaction_number into string with leading zeroes
    # z starts with 0, is later 1 at the last sent packet
    # characters_sent is to be for the number of characters sent so far
    seq_int = 1
    transaction_number = str(int(transaction_int)).zfill(7)
    z = 0
    characters_sent = size

    # start of next packet sent is at index size
    # end of next packet sent is at index size more than the start
    start = size
    end = start + size

    # loop for sending each packet
    while (True):
        # if end is greater than the length of the total payload, means we are at the last packet chunk
        # set z to 1, and set payload_chunk to avoid segmentation fault
        if (end >= len(payload_string)):
            z = 1
            payload_chunk = payload_string[start : ]
        else:
            # otherwise, set payload_chunk from index start to index end
            payload_chunk = payload_string[start : end]

        # set sequence_number to string with leading zeroes
        sequence_number = str(seq_int).zfill(7)

        # format the string of the packet to be sent
        # and print statement to see the packet to be sent
        # send packet_string to server
        packet_string = "ID{0}SN{1}TXN{2}LAST{3}{4}".format(i_ID, sequence_number, transaction_number, z, payload_chunk)
        print("Sending packet\t{0}".format(packet_string))
        udp_clientSock.sendto(packet_string.encode(), (a_IP, int(s_port_receiver)))

        # try-except blocks for catching errors
        # in case there is error (in the event that the packet is lost), 
        # we continue the loop to resend packet
        try:
            ACK, addr = udp_clientSock.recvfrom(1024)
        except socket.error:
            continue
        else:
            # ACK_msg is the message received from server
            # check if the checksum from ACK_msg matches that of the checksum of the current packet_string
            ACK_msg = ACK.decode()
            if ((ACK_msg[-32 : ] == compute_checksum(packet_string)) and (ACK_msg[3 : 10] == sequence_number)):
                # adjust the number of characters_sent to reflect the packet we just sent
                characters_sent = characters_sent + size  

                # if end is greater than or equal to the length of the payload_string
                # this means we are done sending the entire payload
                # print statement for number of characters sent so far (all)
                # and break from the loop
                if (end >= len(payload_string)):
                    print("Succesfully sent ({0}/{1}) characters.".format(len(payload_string), len(payload_string)))
                    break

                # otherwise, we continue sending the next packets
                # print statement for number of characters sent so far
                # adjust the starting and end index, and the sequence number
                print("Succesfully sent ({0}/{1}) characters.".format(characters_sent, len(payload_string)))
                start = start + size
                end = end + size
                seq_int += 1

# function for parsing arguments in command input
# documentation for argparse can be found in https://docs.python.org/3/howto/argparse.html
def parse_cmd(input_list):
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

    # connection via udp, set a timeout of 10, and bind with sender port
    udp_clientSock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    udp_clientSock.settimeout(10)
    udp_clientSock.bind((socket.gethostbyname(socket.gethostname()), c_port_sender))

    # send Intent Message via udp
    udp_clientSock.sendto(INTENT_MESSAGE.encode(), (a_IP, int(s_port_receiver)))

    # print statement to indicate waiting for Accept Message
    print("Waiting to receive Accept Message...\n")
    # receive Accept Message from server via udp
    data = udp_clientSock.recv(1024)
    if len(data) > 0:
        # print statement for transaction number on terminal
        print("TRANSACTION NUMBER IS: {0}\n".format(data.decode()))

        # get the entire payload from file
        payload_string = get_payload(f_filename)

        # get the starting time of the transaction
        start_time = time.time()
        print("-------- FINDING MAX PACKET SIZE --------")
        # call find_max_size to find the size of each chunk of the payload to be sent in each packet
        size = find_max_size(payload_string, int(data), udp_clientSock, a_IP, s_port_receiver, i_ID, start_time)


        print("-------- SENDING OTHER PACKETS --------")
        # call send_payload to send the other packets
        send_payload(int(data), udp_clientSock, f_filename, a_IP, s_port_receiver, c_port_sender, i_ID, payload_string, size)

        print("-------- END OF TRANSACTION --------")
        # get the end time to see how long the transaction took
        # print statement of the transaction time
        end_time = time.time()
        print("Time to send payload: {0}\n".format(round(end_time - start_time), 3))

if __name__ == "__main__":
    main()
