*** Settings ***
Library           Process
Library           ${CURDIR}${/}libraries${/}game_api.py
Suite Setup       Start Web Server
Suite Teardown    Stop Web Server
Test Setup        Initialize Test
Test Teardown     Delete Test Game

*** Variables ***
${PROJECT_ROOT}    ${CURDIR}${/}../..
${GAME_ID}         ${NONE}

*** Test Cases ***
Game Page Is Served
    ${status}    ${page}=    Get Page
    Should Be Equal As Integers    ${status}    200
    Should Contain    ${page}    <title>Kivi, paperi, sakset</title>
    Should Contain    ${page}    Valitse vastustaja.
    Should Contain    ${page}    id="round-history"

All Game Modes Create A Session
    [Template]    Game Mode Creates A Session
    a
    b
    c

Unsupported Game Mode Is Rejected
    ${status}    ${response}=    Create Game    unknown
    Should Be Equal As Integers    ${status}    400
    Should Contain    ${response}[error]    pelimuoto

Easy AI Updates The Score And Reports The Round
    ${status}    ${game}=    Start Game    b
    Should Be Equal As Integers    ${status}    201

    ${status}    ${round}=    Play Move    ${game}[gameId]    s
    Should Be Equal As Integers    ${status}    200
    Should Be Equal    ${round}[status]    round-complete
    Should Be Equal    ${round}[firstMove]    s
    Should Be Equal    ${round}[secondMove]    p
    Should Be Equal    ${round}[winner]    first
    Should Be Equal As Integers    ${round}[score][first]    1
    Should Be Equal As Integers    ${round}[score][second]    0
    Should Be Equal    ${round}[gameOver]    ${FALSE}

Easy AI Tracks Draws Across Rounds
    ${status}    ${game}=    Start Game    b
    Should Be Equal As Integers    ${status}    201

    ${status}    ${first_round}=    Play Move    ${game}[gameId]    s
    Should Be Equal    ${first_round}[winner]    first

    ${status}    ${second_round}=    Play Move    ${game}[gameId]    s
    Should Be Equal    ${second_round}[winner]    draw
    Should Be Equal As Integers    ${second_round}[score][first]    1
    Should Be Equal As Integers    ${second_round}[score][second]    0
    Should Be Equal As Integers    ${second_round}[score][draws]    1
    Should Be Equal    ${second_round}[gameOver]    ${FALSE}
    Should Be Equal As Integers    ${first_round}[history][0][roundNumber]    1
    Should Be Equal As Integers    ${second_round}[history][1][roundNumber]    2
    Should Be Equal    ${second_round}[history][0][winner]    first
    Should Be Equal    ${second_round}[history][1][winner]    draw

First Player Needs A Two-Point Lead To End The Game
    ${status}    ${game}=    Start Game    b
    Should Be Equal As Integers    ${status}    201

    FOR    ${move}    IN    s    k    s    k    k
        ${status}    ${round}=    Play Move    ${game}[gameId]    ${move}
        Should Be Equal As Integers    ${status}    200
    END

    Should Be Equal As Integers    ${round}[score][first]    3
    Should Be Equal As Integers    ${round}[score][second]    2
    Should Be Equal    ${round}[gameOver]    ${FALSE}
    Should Be Equal    ${round}[matchWinner]    ${NONE}

    ${status}    ${round}=    Play Move    ${game}[gameId]    p
    Should Be Equal As Integers    ${status}    200
    Should Be Equal As Integers    ${round}[score][first]    4
    Should Be Equal As Integers    ${round}[score][second]    2
    Should Be Equal    ${round}[gameOver]    ${TRUE}
    Should Be Equal    ${round}[matchWinner]    first

    ${status}    ${error}=    Play Move    ${game}[gameId]    s
    Should Be Equal As Integers    ${status}    409
    Should Contain    ${error}[error]    päättynyt

Second Player Wins With Three Wins And A Two-Point Lead
    ${status}    ${game}=    Start Game    b
    Should Be Equal As Integers    ${status}    201

    FOR    ${move}    IN    s    p    s    k
        ${status}    ${round}=    Play Move    ${game}[gameId]    ${move}
        Should Be Equal As Integers    ${status}    200
    END

    Should Be Equal As Integers    ${round}[score][first]    1
    Should Be Equal As Integers    ${round}[score][second]    3
    Should Be Equal    ${round}[gameOver]    ${TRUE}
    Should Be Equal    ${round}[matchWinner]    second

    ${status}    ${error}=    Play Move    ${game}[gameId]    p
    Should Be Equal As Integers    ${status}    409
    Should Contain    ${error}[error]    päättynyt

Advanced AI Learns The Repeated Player Move
    ${status}    ${game}=    Start Game    c
    Should Be Equal As Integers    ${status}    201

    ${status}    ${first_round}=    Play Move    ${game}[gameId]    p
    Should Be Equal As Integers    ${status}    200
    Should Be Equal    ${first_round}[secondMove]    k
    Should Be Equal    ${first_round}[winner]    first

    ${status}    ${second_round}=    Play Move    ${game}[gameId]    p
    Should Be Equal As Integers    ${status}    200
    Should Be Equal    ${second_round}[secondMove]    k

    ${status}    ${third_round}=    Play Move    ${game}[gameId]    p
    Should Be Equal As Integers    ${status}    200
    Should Be Equal    ${third_round}[secondMove]    s
    Should Be Equal    ${third_round}[winner]    second

Two Players Submit Moves In Turn
    ${status}    ${game}=    Start Game    a
    Should Be Equal As Integers    ${status}    201

    ${status}    ${waiting}=    Play Move    ${game}[gameId]    p
    Should Be Equal As Integers    ${status}    200
    Should Be Equal    ${waiting}[status]    waiting-for-second-player

    ${status}    ${round}=    Play Move    ${game}[gameId]    k
    Should Be Equal As Integers    ${status}    200
    Should Be Equal    ${round}[firstMove]    p
    Should Be Equal    ${round}[secondMove]    k
    Should Be Equal    ${round}[winner]    first
    Should Be Equal As Integers    ${round}[score][first]    1

Invalid Move Is Rejected Without Changing The Game
    ${status}    ${game}=    Start Game    b
    Should Be Equal As Integers    ${status}    201

    ${status}    ${error}=    Play Move    ${game}[gameId]    invalid
    Should Be Equal As Integers    ${status}    400
    Should Contain    ${error}[error]    kivi, paperi tai sakset

    ${status}    ${round}=    Play Move    ${game}[gameId]    s
    Should Be Equal As Integers    ${status}    200
    Should Be Equal    ${round}[secondMove]    p
    Should Be Equal As Integers    ${round}[score][first]    1

Unknown Game Cannot Be Played
    ${status}    ${error}=    Play Move    missing-game    k
    Should Be Equal As Integers    ${status}    404
    Should Contain    ${error}[error]    Peliä ei löydy

*** Keywords ***
Start Web Server
    Start Process    uv    run    python    src/web_app.py
    ...    cwd=${PROJECT_ROOT}
    ...    alias=web_server
    ...    stdout=DEVNULL
    ...    stderr=DEVNULL
    Wait Until Keyword Succeeds    10 seconds    500 milliseconds    Web Server Should Be Ready

Web Server Should Be Ready
    ${status}    ${page}=    Get Page
    Should Be Equal As Integers    ${status}    200

Stop Web Server
    Terminate Process    web_server    kill=True

Initialize Test
    Set Test Variable    ${GAME_ID}    ${NONE}

Delete Test Game
    ${game_id}=    Get Variable Value    \${GAME_ID}    ${NONE}
    IF    $game_id is not None
        ${status}    ${response}=    Delete Game    ${game_id}
        Should Be Equal As Integers    ${status}    200
    END

Start Game
    [Arguments]    ${mode}
    ${status}    ${response}=    Create Game    ${mode}
    IF    $status == 201
        Set Test Variable    ${GAME_ID}    ${response}[gameId]
    END
    RETURN    ${status}    ${response}

Game Mode Creates A Session
    [Arguments]    ${mode}
    ${status}    ${game}=    Start Game    ${mode}
    Should Be Equal As Integers    ${status}    201
    Should Be Equal    ${game}[mode]    ${mode}
    Should Not Be Empty    ${game}[gameId]
