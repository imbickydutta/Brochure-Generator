"""June 2027 edition of Wild Horizons."""
import asyncio
import generate_kenya_wild_horizons as w

w.OUT = w.OUT.with_name("Kenya - 4-12 June 2027.pdf")
w.HOTEL_STAYS.update({
    1: ("Amboseli National Park", "2 nights near the foothills of Mount Kilimanjaro.", ("a5.jpg","a4.jpg","a3.jpg"), "center 50%"),
    4: ("Lake Nakuru National Park", "1 night in Lake Nakuru National Park.", ("n1.jpg","n0.jpg","n3.jpg"), "center 50%"),
    5: ("Masai Mara National Reserve", "2 nights in the Masai Mara National Reserve.", ("t0.jpg","g5.jpg","g4.jpg"), "center 50%"),
})
original = w.build
def june_build():
    html = original().replace("cover.jpg","d02_v1.jpg")
    for day in range(8,17):
        html = html.replace(f"{day:02} January", f"{day-4:02} June")
    return (html.replace("08–12 June","04–12 June").replace("09–12 June","05–12 June")
            .replace("January 2027","June 2027").replace("PrideInn Mara Camp","Masai Mara National Reserve")
            .replace("Sarova Lion Hill Game Lodge","Lake Nakuru National Park"))

prep = w.prep_hotel_photos
def june_photos(*args, **kwargs):
    photos = prep(*args, **kwargs)
    photos.update(prep(w.BASE/"images/kenya/june", args[1], [f for i in (1,4,5) for f in w.HOTEL_STAYS[i][2]]))
    return photos

if __name__ == "__main__":
    w.build = june_build
    w.prep_hotel_photos = june_photos
    compress = w.compress_pdf
    w.compress_pdf = lambda path: compress(path, profiles=((950, 58),))
    asyncio.run(w.main())
