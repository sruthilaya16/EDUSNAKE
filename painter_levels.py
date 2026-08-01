"""
Level definitions for Syntax Painter module
Each level has Python code to paint
"""

class PaintingLevels:
    """Store all painting levels with increasing difficulty"""
    
    LEVELS = [
        # Level 1: Basic print statement
        {
            "level": 1,
            "code": 'print("Hello")',
            "title": "Welcome to Syntax Painting",
            "instructions": "Paint the keyword BLUE and the string YELLOW",
            "time_limit": 60,
            "tokens_to_paint": 2
        },
        
        # Level 2: Variable assignment
        {
            "level": 2,
            "code": 'name = "Alice"',
            "title": "Variables and Strings",
            "instructions": "Variables are GREEN, Strings are YELLOW",
            "time_limit": 60,
            "tokens_to_paint": 3
        },
        
        # Level 3: Numbers appear
        {
            "level": 3,
            "code": 'score = 100',
            "title": "Adding Numbers",
            "instructions": "Variables=GREEN, Numbers=ORANGE",
            "time_limit": 60,
            "tokens_to_paint": 3
        },
        
        # Level 4: Function introduction
        {
            "level": 4,
            "code": 'length = len("Python")',
            "title": "Functions are Here",
            "instructions": "Functions are PURPLE, Variables=GREEN, Strings=YELLOW",
            "time_limit": 75,
            "tokens_to_paint": 4
        },
        
        # Level 5: Full statement
        {
            "level": 5,
            "code": 'total = 10 + 5',
            "title": "Operators Too!",
            "instructions": "Variables=GREEN, Numbers=ORANGE, Operators=RED",
            "time_limit": 75,
            "tokens_to_paint": 4
        },
        
        # Level 6: Multi-type
        {
            "level": 6,
            "code": 'print("Score:", points * 2)',
            "title": "Mixed Challenge",
            "instructions": "Keywords=BLUE, Strings=YELLOW, Variables=GREEN, Operators=RED",
            "time_limit": 90,
            "tokens_to_paint": 5
        },
        
        # Level 7: Function call
        {
            "level": 7,
            "code": 'result = max(scores)',
            "title": "Function Focus",
            "instructions": "Functions=PURPLE, Variables=GREEN",
            "time_limit": 75,
            "tokens_to_paint": 3
        },
        
        # Level 8: Complete line
        {
            "level": 8,
            "code": 'for i in range(5):',
            "title": "Loop Syntax",
            "instructions": "Keywords=BLUE, Variables=GREEN, Functions=PURPLE, Numbers=ORANGE",
            "time_limit": 90,
            "tokens_to_paint": 4
        },
        
        # Level 9: String operation
        {
            "level": 9,
            "code": 'message = "Hello" + "World"',
            "title": "String Operations",
            "instructions": "Variables=GREEN, Strings=YELLOW, Operators=RED",
            "time_limit": 90,
            "tokens_to_paint": 5
        },
        
        # Level 10: Complex example
        {
            "level": 10,
            "code": 'average = sum(numbers) / len(numbers)',
            "title": "Master Painter",
            "instructions": "Variables=GREEN, Functions=PURPLE, Operators=RED",
            "time_limit": 120,
            "tokens_to_paint": 6
        }
    ]
    
    @staticmethod
    def get_level(level_num):
        """Get level data by number (1-indexed)"""
        if 1 <= level_num <= len(PaintingLevels.LEVELS):
            return PaintingLevels.LEVELS[level_num - 1]
        return None
    
    @staticmethod
    def get_total_levels():
        """Get total number of levels"""
        return len(PaintingLevels.LEVELS)