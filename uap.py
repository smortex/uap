#!/usr/bin/env python3

class Product:
    def __init__(self, name, version = None):
        self.name = name
        self.version = version

    def complete(self, extra):
        if self.version:
            self.name = "{}/{}".format(self.name, self.version)
        self.version = extra

    def __repr__(self):
        if self.version:
            return "{}/{}".format(self.name, self.version)
        else:
            return self.name

import ply.lex as lex


# List of token names.   This is always required
tokens = (
    'TOKEN',
    'COMMENT',
    'SEMICOLON',
    'SLASH',
    'LPAREN',
    'RPAREN',
)
states = (
    ('comment', 'exclusive'),
)

t_comment_SEMICOLON  = r';\s*'

# Regular expression rules for simple tokens
t_SLASH = r'/'

def t_LPAREN(t):
    r'[([]'
    t.lexer.begin('comment')
    return t

t_comment_COMMENT = r'[^;)\]]+'

def t_comment_RPAREN(t):
    r'[)\]]'
    t.lexer.begin('INITIAL')
    return t

t_TOKEN = r'[a-zA-Z0-9.]+'

# Define a rule so we can track line numbers
def t_newline(t):
    r'\n+'
    t.lexer.lineno += len(t.value)

# A string containing ignored characters (spaces and tabs)
t_ignore  = ' \t'

t_comment_ignore = ''

def t_comment_error(t):
    print("Illegal character '%s'" % t.value[0])
    t.lexer.skip(1)

# Error handling rule
def t_error(t):
    print("Illegal character '%s'" % t.value[0])
    t.lexer.skip(1)

# Build the lexer
lexer = lex.lex()


import ply.yacc as yacc

def p_expression_expression_product_or_comment(p):
    'expression : expression product_or_comment'
    p[0] = p[1] + [p[2]]

def p_expression_product_or_comment(p):
    'expression : product_or_comment'
    p[0] = [p[1]]

def p_product_or_comment_product(p):
    'product_or_comment : product'
    p[0] = p[1]

def p_product_or_comment_comment(p):
    'product_or_comment : comment'
    p[0] = p[1]

def p_comment(p):
    'comment : LPAREN comments RPAREN'
    p[0] = p[2]

def p_comments_multiple(p):
    'comments : comments SEMICOLON COMMENT'
    p[0] = p[1] + [p[3]]

def p_comments_single(p):
    'comments : COMMENT'
    p[0] = [p[1]]


def p_product(p):
    'product : product SLASH TOKEN'
    p[1].complete(p[3])
    p[0] = p[1]

def p_product_without_version(p):
    'product : TOKEN'
    p[0] = Product(p[1])

# Error rule for syntax errors
def p_error(p):
    print("Syntax error in input!")

# Build the parser
parser = yacc.yacc()

import csv
with open('../ua_parser/tests/ua-stats-2026.csv') as csvfile:
    reader = csv.reader(csvfile)
    for row in reader:
        print(row)
        res = parser.parse(row[0])
        print(res)
        if res == None:
            print(row)


while True:
    try:
        s = input('input> ')
    except EOFError:
        break
    if not s: continue

    #lexer.input(s)
    #while True:
    #    n = lexer.token()
    #    if n == None:
    #        break
    #    print(n)

    result = parser.parse(s, lexer=lexer)
    print(result)
