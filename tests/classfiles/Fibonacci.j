.version 47 0
.class public super Fibonacci
.super java/lang/Object

.method public <init> : ()V
    .code stack 1 locals 1
        aload_0
        invokespecial Method java/lang/Object <init> ()V
        return
    .end code
.end method

.method public static fib : (I)I
    .code stack 3 locals 1
        iload_0
        ifeq LZeroOrOne
        iload_0
        iconst_1
        if_icmpne LTwoOrGreater
LZeroOrOne: iload_0
        ireturn

LTwoOrGreater: iload_0
        iconst_1
        isub
        invokestatic Method Fibonacci fib (I)I
        iload_0
        iconst_2
        isub
        invokestatic Method Fibonacci fib (I)I
        iadd
        ireturn
    .end code
.end method

.end class
