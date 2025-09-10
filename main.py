from keplergl import KeplerGl

def main():
    map_1 = KeplerGl()
    map_1.save_to_html(file_name='first_map.html')


if __name__ == "__main__":
    main()
