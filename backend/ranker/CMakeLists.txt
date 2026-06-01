cmake_minimum_required(VERSION 3.12)
project(tfidf)

find_package(Python3 COMPONENTS Interpreter Development REQUIRED)
find_package(pybind11 CONFIG REQUIRED)

pybind11_add_module(tfidf tfidf.cpp)