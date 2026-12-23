"""play.py on the accurate core: same arguments. Needs SAMEBOY_LIB and SAMEBOY_BOOT"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import play, film
play.Play = film.Actor; play.main()
