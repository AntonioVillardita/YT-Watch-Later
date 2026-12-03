
![](preview%201.png)
![](preview%202.png)
![](preview%203.png)
![](preview%204.png)
![](preview%205.png)
![](preview%206.png)
![](preview%207.png)

# Youtube Watch Later

## Descrizione

Usando spesso youtube, da ragazzino ho scoperto la sezione "Guarda Più Tardi". Arrivò giusto in tempo in mio soccorso per risolvere il mio problema che spesso si verificava, ovvero vedere molti video interessanti già dall'immagine di anteprima ma che avrei dovuto segnare magari tutto manualmente e testualmente in un ".txt".  
Preso dall'euforia di godermi ciò che non ho mai avuto fino a quel momento, ho cominciato a salvarne un po' troppi, fino ad arrivare ai 5.000 cioè il limite che ti consente la piattaforma.  
Quì nasce un nuovo problema, che nonostante abbia provato a contrastare non bastava, ed è quì che nasce l'idea per una nuova possibile soluzione.  
Crearlo da 0 con Python, l'unico linguaggio che conoscevo meglio, con la sua moderna interfaccia grafica "CustomTkinter".  
Questa è la versione non web in Python (CTK) del "Guarda Più Tardi" di Youtube.  
Quasi interamente fatto con IA, ma sempre con la mia supervisione al codice.

## Funzionamento/Esempio di Utilizzo

Attraverso l'API "YouTube Data API v3",  
(voi dovrete inserire la vostra API Key nel file "config.py")  
ed inserendo l'URL del video nell'apposita barra, si otterranno i principali dati dei video ovvero Titolo Video, Nome Canale, Durata, e Anteprima.  
L'immagine di anteprima è cliccabile per andare direttamente al video nel Browser; con i comandi per modificare i dati già inseriti, eliminare un video inserito, modificare i dati prima dell'inserimento, creare, rinominare o eliminare una cartella/playlist.  
La Home rimarrà sempre vuota, perciò serve creare la prima cartella/playlist come destinazione per il primo video, comodo per dividere tutti i video inseriti per categoria.  
Ho ottimizzato le performance implementando un sistema di Caching che ottimizza la quantità e la velocità per le richieste API delle thumbnails ed il peso dei widget durante la visualizzazione, tale da permettere anche di mostrare centinaia di video contemporaneamente nella stessa playlist.  

## Installazione

**È richiesta la versione minima v3.7 di Python.**  
[Aggiorna](https://www.python.org/downloads/)

Installa il Framework grafico moderno da terminale:
```
pip install customtkinter
```

Installa la Libreria per mostrare le immagini di anteprima:
```
pip install pillow
```
