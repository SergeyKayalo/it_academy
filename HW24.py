from time import sleep

import pytest
from playwright.sync_api import Page, expect, TimeoutError



# ---------------------------input-----------------------------
def test_input_positive(page: Page):
    test_email = "test@gmail.com"
    page.goto("https://www.qa-practice.com/elements/input/email")
    page.locator("input[id='id_email']").fill(test_email)
    page.keyboard.press("Enter")
    expect(page.locator("#result-text")).to_have_text(test_email)


def test_input_negative(page: Page):
    test_email = "testgmail.com"
    page.goto("https://www.qa-practice.com/elements/input/email")
    page.locator("input[id='id_email']").fill(test_email)
    page.keyboard.press("Enter")
    expect(page.locator("#error_1_id_email > strong:nth-child(1)")).to_have_text("Enter a valid email address.")


#---------------------------button----------------------
def test_button_positive(page: Page):
    page.goto("https://www.qa-practice.com/elements/button/disabled")
    button = page.locator("#submit-id-submit")
    expect(button).to_be_disabled()
    page.locator("#id_select_state").select_option("Enabled")
    expect(button).to_be_enabled()
    button.click()
    expect(page.locator("#result-text")).to_have_text("Submitted")

def test_button_negative(page: Page):
    page.goto("https://www.qa-practice.com/elements/button/disabled")
    button = page.locator("#submit-id-submit")
    expect(page.locator("#submit-id-submit")).to_be_disabled()
    with pytest.raises(TimeoutError, match="element is not enabled"):
        button.click(timeout=1000)


#------------------------Checkboxes------------------------------------
def test_checkbox_positive(page: Page):
    page.goto("https://www.qa-practice.com/elements/checkbox/single_checkbox")
    checkbox = page.locator("#id_checkbox_0")
    expect(checkbox).not_to_be_checked()
    checkbox.check()
    expect(checkbox).to_be_checked()
    page.locator("#submit-id-submit").click()
    expect(page.locator("#result-text")).to_be_visible()
    expect(page.locator("#result-text")).to_have_text("select me or not")

def test_checkbox_negative(page: Page):
    page.goto("https://www.qa-practice.com/elements/checkbox/single_checkbox")
    checkbox = page.locator("#id_checkbox_0")
    expect(checkbox).not_to_be_checked()
    page.locator("#submit-id-submit").click()
    expect(page.locator("#result-text")).not_to_be_visible()


#--------------------------Select--------------------------------------------
def test_select_positive(page: Page):
    page.goto("https://www.qa-practice.com/elements/select/mult_select")
    button = page.locator("#submit-id-submit")
    page.locator("#id_choose_the_place_you_want_to_go").select_option("Sea")
    page.locator("#id_choose_how_you_want_to_get_there").select_option("Bus")
    page.locator("#id_choose_when_you_want_to_go").select_option("Tomorrow")
    button.click()
    expect(page.locator("#result-text")).to_have_text("to go by bus to the sea tomorrow")


def test_select_negative(page: Page):
    page.goto("https://www.qa-practice.com/elements/select/mult_select")
    button = page.locator("#submit-id-submit")
    page.locator("#id_choose_the_place_you_want_to_go").select_option("Sea")
    #page.locator("#id_choose_how_you_want_to_get_there").select_option("Bus")
    page.locator("#id_choose_when_you_want_to_go").select_option("Tomorrow")
    button.click()
    expect(page.locator("#result-text")).not_to_be_visible()


#------------------------------new tab--------------------------------
def test_tab_positive(page: Page):
    page.goto("https://www.qa-practice.com/elements/new_tab/link")
    pages_before = len(page.context.pages)
    with page.context.expect_page() as new_page_info:
        page.locator('//*[@id="new-page-link"]').click()
    new_page = new_page_info.value
    new_page.wait_for_url("**/new_page")
    expect(new_page.locator('#result')).to_have_text("I am a new page in a new tab")
    pages_after = len(page.context.pages)
    assert pages_after > pages_before

def test_tab_negative(page: Page):
    page.goto("https://www.qa-practice.com/elements/new_tab/link")
    pages_before = len(page.context.pages)
    page.locator('#req_header').click() # клик по раскрывающемуся списку, а не ссылке
    page.wait_for_timeout(1500)
    pages_after = len(page.context.pages)
    assert pages_after == pages_before


#----------------------text area-------------------------------
def test_text_positive(page: Page):
    page.goto("https://www.qa-practice.com/elements/textarea/single")
    textarea = page.locator('#id_text_area')
    textarea.fill("один\nдва\nтри")
    is_valid = textarea.evaluate("el => el.checkValidity()")
    assert is_valid is True
    validation_message = textarea.evaluate("el => el.validationMessage")
    assert validation_message == ''
    page.locator('#submit-id-submit').click()
    expect(page.locator('#result-text')).to_have_text("один два три")


def test_text_negative(page: Page):
    page.goto("https://www.qa-practice.com/elements/textarea/single")
    textarea = page.locator('#id_text_area')
    # 1. Проверяем, что текст в поле не прошел валидацию
    is_valid = textarea.evaluate("el => el.checkValidity()")
    assert is_valid is False, "Ошибка: HTML5 валидация не сработала!"
    # 2. Проверяем текст ошибки, который показывает браузер
    validation_message = textarea.evaluate("el => el.validationMessage")
    print(f"Текст ошибки от браузера: {validation_message}")
    assert validation_message != ''


#---------------------Alerts---------------------
def test_alerts_positive(page: Page):
    page.goto("https://www.qa-practice.com/elements/alert/prompt")
    def handle_dialog(dialog):
        assert dialog.type == "prompt"
        assert "Please enter some text" in dialog.message
        dialog.accept("Test 123")
    page.once("dialog", handle_dialog)
    page.locator('.a-button').click()
    expect(page.locator('#result-text')).to_have_text("Test 123")


def test_alerts_negative(page: Page):
    page.goto("https://www.qa-practice.com/elements/alert/prompt")
    def handle_dialog(dialog):
        assert dialog.type == "prompt"
        assert "Please enter some text" in dialog.message
        dialog.dismiss()
    page.once("dialog", handle_dialog)
    page.locator('.a-button').click()
    expect(page.locator('#result-text')).to_have_text("You canceled the prompt")


#----------------------Drag and Drop----------------------
def test_dragndrop_positive(page: Page):
    page.goto("https://www.qa-practice.com/elements/dragndrop/images")
    source = page.locator('.rect-draggable')
    target = page.locator('#rect-droppable2')
    source.hover()
    page.mouse.down()
    target.hover()
    page.mouse.up()
    expect(page.locator('#rect-droppable2 > p:nth-child(1)')).to_have_text("Dropped!")


def test_dragndrop_negative(page: Page):
    page.goto("https://www.qa-practice.com/elements/dragndrop/images")
    source = page.locator('.rect-draggable')
    target = page.locator('#req_header')
    source.hover()
    page.mouse.down()
    target.hover()
    page.mouse.up()
    expect(page.locator('#rect-droppable2 > p:nth-child(1)')).not_to_be_visible()


#-------------------------Iframes--------------------------
def test_iframe_positive(page: Page):
    page.goto("https://www.qa-practice.com/elements/iframe/iframe_page")
    iframe = page.frame_locator('iframe')
    iframe.locator(".navbar-toggler-icon").click()
    expect(iframe.locator('.col-sm-4 > h4:nth-child(1)')).to_be_visible()


def test_iframe_negative(page: Page):
    page.goto("https://www.qa-practice.com/elements/iframe/iframe_page")
    iframe = page.frame_locator('iframe')
    expect(iframe.locator('.col-sm-4 > h4:nth-child(1)')).not_to_be_visible()


#-------------------------Pop-Up----------------------------
def test_popup_positive(page: Page):
    page.goto("https://www.qa-practice.com/elements/popup/modal")
    modal = page.locator('#exampleModal')
    expect(modal).not_to_be_visible()
    page.locator('button.btn:nth-child(3)').click()
    expect(modal).to_be_visible()
    page.locator("#id_checkbox_0").check()
    page.locator("button.btn:nth-child(2)").click() #click Send
    expect(page.locator("#result-text")).to_have_text("select me or not")


def test_popup_negative(page: Page):
    page.goto("https://www.qa-practice.com/elements/popup/modal")
    modal = page.locator('#exampleModal')
    expect(modal).not_to_be_visible()
    page.locator('button.btn:nth-child(3)').click()
    expect(modal).to_be_visible()
    page.locator("button.btn:nth-child(1)").click() #click Close
    expect(page.locator("#result-text")).not_to_be_visible()





