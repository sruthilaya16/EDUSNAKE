"""
Token Parser for Syntax Painting Module
Parses Python code into syntax-colored tokens
"""
import re

class TokenParser:
    """Parse Python code into syntax tokens"""
    
    # Python keywords
    KEYWORDS = {
        'False', 'None', 'True', 'and', 'as', 'assert', 'async', 'await',
        'break', 'class', 'continue', 'def', 'del', 'elif', 'else',
        'except', 'finally', 'for', 'from', 'global', 'if', 'import',
        'in', 'is', 'lambda', 'nonlocal', 'not', 'or', 'pass',
        'raise', 'return', 'try', 'while', 'with', 'yield', 'print'
    }
    
    # Built-in functions
    FUNCTIONS = {
        'abs', 'all', 'any', 'ascii', 'bin', 'bool', 'breakpoint',
        'bytearray', 'bytes', 'callable', 'chr', 'classmethod',
        'compile', 'complex', 'delattr', 'dict', 'dir', 'divmod',
        'enumerate', 'eval', 'exec', 'filter', 'float', 'format',
        'frozenset', 'getattr', 'globals', 'hasattr', 'hash',
        'help', 'hex', 'id', 'input', 'int', 'isinstance',
        'issubclass', 'iter', 'len', 'list', 'locals', 'map',
        'max', 'memoryview', 'min', 'next', 'object', 'oct',
        'open', 'ord', 'pow', 'property', 'range', 'repr',
        'reversed', 'round', 'set', 'setattr', 'slice',
        'sorted', 'staticmethod', 'str', 'sum', 'super',
        'tuple', 'type', 'vars', 'zip'
    }
    
    @staticmethod
    def parse_code(code):
        """
        Parse Python code into tokens with syntax types
        
        Returns: List of dictionaries
        [
            {
                'text': 'print',
                'type': 'keyword',  # 'keyword', 'string', 'number', 'variable', 'function'
                'position': (x, y),  # Will be set by painting screen
                'color': None,  # Current color (None if not painted)
                'correct_color': (r, g, b)  # What color it should be
            },
            ...
        ]
        """
        tokens = []
        
        # Split code into words and symbols
        # Simple regex to capture words, numbers, strings, and symbols
        pattern = r'(\".*?\"|\'.*?\'|\b\w+\b|[^\w\s])'
        matches = re.findall(pattern, code)
        
        for match in matches:
            token_type = TokenParser._get_token_type(match)
            tokens.append({
                'text': match,
                'type': token_type,
                'position': None,  # Will be set by screen
                'color': None,  # Current paint color
                'correct_color': TokenParser._get_correct_color(token_type)
            })
        
        return tokens
    
    @staticmethod
    def _get_token_type(token):
        """Determine the type of a token"""
        # Check for string
        if (token.startswith('"') and token.endswith('"')) or \
           (token.startswith("'") and token.endswith("'")):
            return 'string'
        
        # Check for number (integer or float)
        if token.replace('.', '', 1).isdigit():
            return 'number'
        
        # Check for keyword
        if token in TokenParser.KEYWORDS:
            return 'keyword'
        
        # Check for function
        if token in TokenParser.FUNCTIONS:
            return 'function'
        
        # Check if it's a variable (word that's not special)
        if token.isalpha() and len(token) > 0:
            return 'variable'
        
        # Default to 'operator' for symbols like =, +, -, etc.
        return 'operator'
    
    @staticmethod
    def _get_correct_color(token_type):
        """Get the correct color for a token type"""
        # Color mapping directly (no import needed)
        color_map = {
            'keyword': (65, 105, 225),      # Royal Blue
            'string': (255, 215, 0),        # Gold/Yellow
            'number': (255, 140, 0),        # Dark Orange
            'variable': (34, 139, 34),      # Forest Green
            'function': (138, 43, 226),     # Blue Violet
            'operator': (220, 20, 60),      # Crimson Red
        }
        
        return color_map.get(token_type, (255, 255, 255))  # White default