import binascii
import sys

def reference_to_list(file_name):
    block_list = []
    with open(file_name, 'rb') as f:
        # each message is 16 bytes, read 16 bytes at a time
        while byte := f.read(16):
            block_list.append(byte.hex())
    return block_list

def smallest_gap1(req_num, type_list):
    smallest = 99999
    last_idx = None
    for i in range(len(type_list)):
        if type_list[i] == req_num:
            if last_idx != None and i - last_idx < smallest:
                smallest = i - last_idx
            last_idx = i
    return smallest

def smallest_gap2(req_num1, req_num2, req1_size, type_list):
    smallest = 99999
    last_idx = None
    for i in range(len(type_list)):
        if (type_list[i] == req_num1) or (type_list[i] == req_num2):
            if last_idx != None and i - last_idx < smallest and i - last_idx != req1_size:
                smallest = i - last_idx
            last_idx = i
    return smallest

def fill_out(type_list):
    last_req = 0
    for i in range(1, len(type_list)):
        if type_list[i] != None:
            type_size = i - last_req
            if type_size == 2:
                type_list[i-1] = "ACCOUNT"
            if type_size == 4:
                type_list[i-3] = "ACCOUNT"
                type_list[i-2] = "ACCOUNT"
                type_list[i-1] = "AMOUNT"
            if type_size == 5:
                type_list[i-4] = "ACCOUNT"
                type_list[i-3] = "ACCOUNT"
                type_list[i-2] = "AMOUNT"
                type_list[i-1] = "SEND_TYPE"
            last_req = i
    type_size = len(type_list) - last_req
    le = len(type_list)
    if type_size == 2:
        type_list[le-1] = "ACCOUNT"
    if type_size == 4:
        type_list[le-3] = "ACCOUNT"
        type_list[le-2] = "ACCOUNT"
        type_list[le-1] = "AMOUNT"
    if type_size == 5:
        type_list[le-4] = "ACCOUNT"
        type_list[le-3] = "ACCOUNT"
        type_list[le-2] = "AMOUNT"
        type_list[le-1] = "SEND_TYPE"

def message_size(req, type_list):
    idx = type_list.index(req)          
    for j in range(idx + 1, len(type_list)):
        if type_list[j] is not None:   
            return j - idx
    return len(type_list) - idx 

def identify(b_list):
    type_list = [None] * len(b_list)
    ordering = []

    # marks all of the first requests type
    for i in range(len(b_list)):
        if b_list[0] == b_list[i]:
            type_list[i] = "REQUEST1"

    # find the smallest gap between two of these requests
    # identified 1/3 of the types 
    req1_size = smallest_gap1("REQUEST1", type_list)

    ordering.append(req1_size)
    # now use that to find the ciphertext of a 2nd type
    req2_idx = None
    for i in range(len(type_list)):
        if i + req1_size < len(type_list):
            if type_list[i] == "REQUEST1" and type_list[i + req1_size] != "REQUEST1":
                req2_idx = i + req1_size
                break

    # marks all of the second requests type

    for i in range(len(b_list)):
        if b_list[req2_idx] == b_list[i]:
            type_list[i] = "REQUEST2"
    
    req2_size = smallest_gap2("REQUEST1", "REQUEST2", req1_size, type_list)
    
    req3_size = 11 - req2_size - req1_size
    ordering.append(req2_size)
    ordering.append(req3_size)
    # find 3rd type
    req3_idx = None
    for i in range(len(type_list)):
            if i + req1_size < len(type_list):
                if type_list[i] == "REQUEST1" and type_list[i + req1_size] != "REQUEST1":
                    if type_list[i + req1_size] != "REQUEST2":
                        req3_idx = i + req1_size
                        break

    if req3_idx == None:
        for i in range(len(type_list)):
            if i + req2_size < len(type_list):
                if type_list[i] == "REQUEST2" and type_list[i + req2_size] != "REQUEST2":
                    if type_list[i + req2_size] != "REQUEST1":    
                        req3_idx = i + req2_size
                        break

    for i in range(len(b_list)):
            if b_list[req3_idx] == b_list[i]:
                type_list[i] = "REQUEST3"

    # done labeling all requests, now fill out rest

    fill_out(type_list)
    
    return type_list, ordering

def find_accounts(req, req_size, type_list):
    acc1, acc2 = None, None
    for i in range(len(type_list)):
        if type_list[i] == req:
            if req_size == 2:
                acc1 = i+1
            else:
                acc1 = i+1
                acc2 = i+2
            break
    return acc1, acc2
    
def main():

    if len(sys.argv) != 2:
        print(f"Usage: python3 {sys.argv[0]} <filename>", file=sys.stderr)
        sys.exit(1)
        
    file_name = sys.argv[1]
    b_list = reference_to_list(file_name)
    type_list, req_order = identify(b_list)


    # find request associated with transfer
    transf = None
    invoice = None
    check = None

    for i in range(len(req_order)):
        if req_order[i] == 5:
            transf = "REQUEST" + str(i+1)
        if req_order[i] == 4:
            invoice = "REQUEST" + str(i+1)
        if req_order[i] == 2:
            check = "REQUEST" + str(i+1)

    # now each req corresponds to their respective request number
    # now rename
    for i in range(len(type_list)):
        if type_list[i] == transf:
            type_list[i] = "TRANSFER"
        elif type_list[i] == invoice:
            type_list[i] = "INVOICE"
        elif type_list[i] == check:
            type_list[i] = "BALANCE"

    
    invoice_amt = None
    invoice_acc = None
    for i in range(len(type_list)):
        if type_list[i] == "INVOICE":
            invoice_amt = i+3
            invoice_acc = b_list[i + 1]

    amt_idx = None
    for i in range(len(type_list)):
        if (type_list[i] == "TRANSFER") and (b_list[i+1] == invoice_acc):
            amt_idx = i+3
            break
    
    b_list[amt_idx] = b_list[invoice_amt]

    with open("task4.out", "wb") as file:
        for i in range(len(b_list)):
            file.write(bytes.fromhex(b_list[i]))

    for i in range(len(type_list)):
        print(type_list[i])

    return




main()