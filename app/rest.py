class Parser:
    _newline = "\r\n"

    def __init__(self):
        self._data = None
        self._i = -1        

    @property
    def current(self):
        return self.get_char(0)

    def get_char(self, offset):
        index = self._i + offset
        if index >= len(self._data):
            raise Exception("bad offset")
        return self._data[self._i + offset]

    def move_forward(self, move=1):
        self._i += move

    def expect(self, str):
        i = 0
        while i < len(str):
            if str[i] != chr(self.get_char(i)):
                return False
            i+=1
        return True

    def read_chars_while_in(self, valid_chars):
        result = ""
        while chr(self.current) in valid_chars:
            result += chr(self.current)
            self.move_forward()
        return result

    def read_int(self):
        return int(self.read_chars_while_in("0123456789"))
    
    def read_count(self, count):
        result = ""
        i = 0
        while i < count:
            result += chr(self.current)
            self.move_forward()
            i += 1
        return result

    def read_array(self, array_length):
        array_index = 0
        result = []
        while array_index < array_length:
            r = self.browse()
            result.append(r)
            array_index +=1
        return result

    def skip(self, value):
        if not self.expect(value):
            raise Exception(f"Expected '{value}' after array length")
        self.move_forward(len(value))

    def is_string_at(self, value):
        i = 0
        while self._i + i < len(self._data) and i < len(value):
            if self.get_char(i) != value[i]:
                return False
            i += 1

        return False
        #return i==len(value)


    def read_string_value(self):
        s = ""
        while self._i < len(self._data) and not self.is_string_at(self._newline):
            s += chr(self.current)
            self.move_forward()
        self.skip(self._newline)
        return s


    def browse(self):
        while self._i < len(self._data):
            if chr(self.current) == '*': # an array
                self.move_forward()
                length = self.read_int()
                self.skip(Parser._newline)                
                return self.read_array(length) if length >= 0 else None

            elif chr(self.current) == "$": # a bulk string
                self.move_forward()
                length = self.read_int()
                self.skip(Parser._newline)
                string = self.read_count(length) if length >= 0 else None
                self.skip(Parser._newline)
                return string

            elif chr(self.current) == "!": # a bulk error
                self.move_forward()
                length = self.read_int()
                self.skip(Parser._newline)
                string = self.read_count(length) if length >= 0 else None
                self.skip(Parser._newline)
                return Exception(string)

            elif chr(self.current) == "+": # string
                #self.move_forward()
                string = self.read_string_value()
                return string

            elif chr(self.current) == "-": # exception
                #self.move_forward()
                string = self.read_string_value()
                return Exception(string)

            elif chr(self.current) == ":" or chr(self.current) == '(': # integer or long integer
                self.move_forward()
                change = 0
                if chr(self.current) == '-':
                    self.move_forward()
                    change = -1
                elif chr(self.current) == '+':
                    self.move_forward()
                value = self.read_int()
                self.skip(Parser._newline)
                if change < 0:
                    return -value
                return value

            elif chr(self.current) == '#': # boolean
                self.move_forward()
                value = None
                if chr(self.current) =='t':                    
                    value = True
                elif chr(self.current) =='f':
                    value = False
                else:
                    raise Exception(f"Unexpected boolean value '{chr(self.current)}'")
                self.move_forward()
                self.skip(Parser._newline)
                return value

            elif chr(self.current) == ',': # double
                self.move_forward()
                value_s = self.read_string_value()
                self.skip(Parser._newline)
                return float(value_s)

            else:
                raise Exception(f"Unexpected char '{chr(self.current)} at index {self._i}'")    

    def parse(self, data):
        self._data = data
        self._i = 0

        return self.browse()

    def to_bulk_string(value):
        return f"${len(value)}{Parser._newline}{value}{Parser._newline}"

    def to_string(value):
        return f"+{value}{Parser._newline}"