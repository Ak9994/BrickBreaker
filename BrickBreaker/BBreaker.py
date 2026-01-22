#Brick Breaker Setup & Logic
############################
import tkinter as tk
# Base class
class playcomponent(object):
    def __init__(self,canvas,item):
        self.item = item
        self.canvas = canvas
    def move(self,x,y):
        self.canvas.move(self.item,x,y)
    def position(self):
        return self.canvas.coords(self.item)
    def delete(self):
        self.canvas.delete(self.item) 
# Paddle class 
class paddle(playcomponent):
    def __init__(self, canvas,x,y):
        self.height = 5
        self.width = 100
        self.ball = None
        item = canvas.create_rectangle(x-self.width/2,
                                       y-self.height/2,
                                       x+self.width/2,
                                       y+self.height/2,
                                       fill ="green")
        super(paddle,self).__init__(canvas,item)
    def set_ball(self,ball):
        self.ball = ball
    def move(self,dist):
        loc = self.position()
        width = self.canvas.winfo_width()
        if loc[2]+dist<= width and loc[0]+dist>=0:
            super(paddle,self).move(dist,0)
            if self.ball is not None:
                self.ball.move(dist,0)
# Ball class      
class ball(playcomponent):
    def __init__(self,canvas,x,y):
        self.radius = 10
        self.speed = 10
        self.direction = [-1,1]
        item = canvas.create_oval(x - self.radius,
                                  y - self.radius,
                                  x + self.radius,
                                  y + self.radius,
                                  fill="red")
        super(ball,self).__init__(canvas,item)

    def update(self):
        position = self.position()
        width = self.canvas.winfo_width()
        if position[1] <= 0:
            self.direction[1]*= -1
        if position[2] >= width or position[0] <= 0:
            self.direction[0]*= -1
        
        x = self.direction[0] * self.speed
        y = self.direction[1] * self.speed
        self.move(x,y)

    def intersect(self,component):
        coord = self.position()
        x = (coord[0]+coord[2])*0.5
        if len(component) == 1:
            comp = component[0]
            coord = comp.position()
            if x <= coord[0]:
                self.direction[0] = -1
            elif x >= coord[2]:
                self.direction[2] = 1
        elif len(component) > 1:
            self.direction[1] *= -1

        for comp in component:
            if isinstance(comp,brick):
                comp.hit()
# Brick Class
class brick(playcomponent):
    #color array for HP indicator
    colorarray = { 1: "LightBlue", 2: "lightgreen", 3: "orange" }

    def __init__(self,canvas,x,y,hits):
        self.height = 10
        self.width  = 20
        self.hits = hits
        color = brick.colorarray[hits]
        item = canvas.create_rectangle(x - self.width/2,
                                       y - self.height/2,
                                       x + self.width/2,
                                       y + self.height/2,
                                       fill=color,
                                       tags="brick")
        super(brick,self).__init__(canvas,item)
    
    def hit(self):
        self.hits -= 1
        if self.hits == 0:
            self.delete()
        else:
            self.canvas.itemconfig(self.item, fill = brick.colorarray[self.hits])
#Game Loop
class game(tk.Frame):
    def __init__(self,master):
        super(game,self).__init__(master)
        self.width = 1000
        self.height = 400
    #create the frame
        self.canvas = tk.Canvas(self,
                                bg='Beige',
                                width=self.width,
                                height=self.height)
    #organize to blocks
        self.canvas.pack()
        self.pack()
    #empty list/dict
        self.items = { }
        self.ball = None
    #Create Paddle object
        self.paddle = paddle(self.canvas,self.width/2,320) 
        self.items[self.paddle.item] = self.paddle
        self.hud = None
        self.game_init()
        self.canvas.focus_set()
        #Move paddle left/right
        self.canvas.bind('<Left>', lambda _: self.paddle.move(-20))
        self.canvas.bind('<Right>', lambda _: self.paddle.move(20))
        #bricks
        for target in range(100,self.width-100,25):
            self.display_bricks(target+20,50,1)
            self.display_bricks(target+20,70,2)
            self.display_bricks(target+20,120,3)
            
    def start_game(self):
        self.display_ball()
        self.canvas.unbind('<space>')
       
    def game_init(self):
        self.start_game()
        self.paddle.ball = None
    
    def display_ball(self):

        if self.ball is not None:
            self.ball.delete()

        paddle_pos = self.paddle.position()
        x = (paddle_pos[0]+paddle_pos[2])*0.5
        self.ball = ball(self.canvas,x,300)
        self.paddle.set_ball(self.ball)
    
    def display_bricks(self,x,y,hits):
        Brick = brick(self.canvas,x,y,hits)
        self.items[Brick.item] = Brick

    def game_loop(self):
        self.verify_collisions()
        num_bricks = len(self.canvas.find_withtag("brick"))
        if num_bricks == 0:
            self.ball.speed = None
        else:
            self.ball.update()
            #repeat after 50ms
            self.after(50,self.game_loop)

    def verify_collisions(self):
        ball_coord = self.ball.position()
        item = self.canvas.find_overlapping(*ball_coord)
        #list of objects colliding with ball
        objects = [ self.items[x] for x in item if x in self.items]
        self.ball.intersect(objects)
#main
if __name__ == "__main__":
    root = tk.Tk()
    root.title("BBreaker")
    Game = game(root)
    Game.mainloop()








