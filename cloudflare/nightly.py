"""What happens around the nightly copy (D98): somebody must hear when it is missing, and it gets a second chance."""
CHECK_HOUR = 9  # a copy that never ran, or was cut off, raises no error; the morning check finds it

FAILED = ('⚠️ Sarhad LC: ma’lumotlar nusxasi olinmadi.\nSayt ishlayapti, lekin bugungi zaxira yo‘q. '
          'Dasturchiga xabar bering.')
LATE = ('ℹ️ Sarhad LC: tungi nusxa o‘z vaqtida olinmagan edi, hozir qayta olindi.\n'
        'Hammasi joyida, lekin dasturchiga aytib qo‘ying.')


async def guarded(copy, tell):
    """A copy that fails in silence is found out only on the day it is needed."""
    try:
        await copy()
    except Exception:
        await tell(FAILED)
        raise


async def second_chance(is_done, copy, tell):
    try:
        done = await is_done()
    except Exception:
        done = False  # the copy itself will show whether D1 answers
    if not done:
        await guarded(copy, tell)
        await tell(LATE)
