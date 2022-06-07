# cs145-project

The following Python libraries were used:
1. sys
2. socket
3. hashlib
4. argparse
5. math
6. time

The file sender.py can be run the following ways:
1. With no flags: 
   1. python3 sender.py - This command runs the file with default values

2. With flags: variations of usage of flags
   1. Example with all flags being used
      1. python3 sender.py -f path/to/file.txt -a 10.0.7.141 -s 9000 -c 1234 -i CS143145

   2. Example with only two flags being used
      1. python3 sender.py -f path/to/file.txt -a 10.0.7.141
         1. With the example above, the -s, -c, and -i flags would use default values.
      2. python3 sender.py -c 1234 -i CS143145
         1. With the example above, the -f, -a, and -s flags would use default values.

Notes:
- The flags stand for each of the following:
  - -f filename_of_payload
  - -a ip_address_of_receiver
  - -s port_of_receiver
  - -c port_of_sender
  - -i assigned_id
- The following are the default values for the flags:
   - -f: 8e1292ed.txt
   - -a: 10.0.7.141
   - -s: 9000
   - -c: 6737
   - -i: 8e1292ed
- Arguments in the command should follow the format <flag> <value> <flag> <value>
  - For example:
    - python3 sender.py -a 10.0.7.141 -s 9000
  - Note the spaces.
- The flags in the command can be arranged in any order.
- Also note that if the transaction takes less than 120 seconds, we must wait a bit until the 120 seconds mark to try a new transaction.