// Box.asm   K = 65
// While a key is pressed: black box at rows 65..84, 32 pixels (2 words) wide,
// from the left edge. When the key is released the box disappears.

(LOOP)
    @KBD
    D=M
    @BLACK
    D;JNE          // key pressed -> black
    @color
    M=0            // no key -> white
    @DRAW
    0;JMP

(BLACK)
    @color
    M=-1           // all 16 bits 1 = black

(DRAW)
    // addr = SCREEN + 32*65 = 16384 + 2080
    @2080          // 32 * K  (change this to move the box)
    D=A
    @SCREEN
    D=D+A
    @addr
    M=D
    @20            // number of rows (box height)
    D=A
    @rows
    M=D

(ROW)
    @color         // first word of the row
    D=M
    @addr
    A=M
    M=D
    @color         // second word of the row
    D=M
    @addr
    A=M+1
    M=D

    @32            // go to the next row
    D=A
    @addr
    M=D+M
    @rows
    MD=M-1
    @ROW
    D;JGT          // rows left -> draw next row

    @LOOP
    0;JMP
